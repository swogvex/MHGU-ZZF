package io.github.swogvex.zzf;

import java.io.Closeable;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.io.RandomAccessFile;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.zip.CRC32;
import java.util.zip.Inflater;

/** ZZF's pack, a zip with the whole MHGU-ZZF folder, in the phone or behind a link. Only the parts asked for are read,
 *  so an update downloads the files that changed and nothing else. */
final class Pack {
    static final String ROOT = "MHGU-ZZF/";
    private static final int TAIL = 65557;  // the longest end of a zip
    private static final int END = 0x06054b50, ENTRY = 0x02014b50, LOCAL = 0x04034b50;
    private static final int MOST = 16 << 20;  // of a list of files: ZZF's takes 200 kB
    private static final int RANGE = 4 << 20, GAP = 64 << 10;

    /** Any part of the zip. */
    interface Source extends Closeable {
        long size() throws IOException;
        byte[] read(long at, int count) throws IOException;
        @Override default void close() throws IOException {}
    }

    static final class Entry {
        String name;  // inside MHGU-ZZF
        int method, packed, size, crc;
        long at;
    }

    interface Each { void file(Entry entry, byte[] data) throws IOException; }

    final Source source;
    final List<Entry> entries = new ArrayList<>();
    final String version;
    private final long directory;

    Pack(Source source) throws IOException {
        this.source = source;
        long size = source.size();
        int count = (int) Math.min(TAIL, size);
        ByteBuffer tail = wrap(source.read(size - count, count));
        int end = count - 22;
        while (end >= 0 && tail.getInt(end) != END) end--;
        if (end < 0) throw new IOException("not a zip, or cut short");
        int number = tail.getShort(end + 10) & 0xffff;
        int length = tail.getInt(end + 12);
        directory = tail.getInt(end + 16) & 0xffffffffL;
        if (length < 0 || length > MOST || directory + length > size) throw new IOException("damaged zip");
        ByteBuffer d = wrap(source.read(directory, length));
        String found = null;
        for (int i = 0, p = 0; i < number; i++) {
            if (p + 46 > length || d.getInt(p) != ENTRY) throw new IOException("damaged zip");
            Entry e = new Entry();
            e.method = d.getShort(p + 10);
            e.crc = d.getInt(p + 16);
            e.packed = d.getInt(p + 20);
            e.size = d.getInt(p + 24);
            int name = d.getShort(p + 28) & 0xffff;
            e.at = d.getInt(p + 42) & 0xffffffffL;
            if (p + 46 + name > length || e.packed < 0 || e.size < 0) throw new IOException("damaged zip");
            String path = new String(d.array(), p + 46, name, StandardCharsets.UTF_8);
            p += 46 + name + (d.getShort(p + 30) & 0xffff) + (d.getShort(p + 32) & 0xffff);
            if (path.endsWith("/")) continue;
            if (!path.startsWith(ROOT) || path.contains("\\") || ("/" + path + "/").contains("/../"))
                throw new IOException("not ZZF's pack: " + path);
            e.name = path.substring(ROOT.length());
            entries.add(e);
        }
        for (Entry e : entries) if (e.name.equals("version.txt") && Math.max(e.packed, e.size) < 1000) found = new String(read(e), StandardCharsets.UTF_8).trim();
        if (found == null) throw new IOException("not ZZF's pack");
        version = found;
        Collections.sort(entries, (a, b) -> Long.compare(a.at, b.at));
    }

    private byte[] read(Entry entry) throws IOException {
        byte[][] out = new byte[1][];
        read(Collections.singletonList(entry), (e, data) -> out[0] = data);
        return out[0];
    }

    /** Gives every wanted file, unpacked and checked. Files close to each other come in one request. */
    void read(List<Entry> wanted, Each each) throws IOException {
        List<Entry> sorted = new ArrayList<>(wanted);
        Collections.sort(sorted, (a, b) -> Long.compare(a.at, b.at));
        for (int i = 0; i < sorted.size(); ) {
            long from = sorted.get(i).at, to = end(sorted.get(i));
            int j = i + 1;
            while (j < sorted.size() && sorted.get(j).at - to < GAP && end(sorted.get(j)) - from < RANGE) to = end(sorted.get(j++));
            to = Math.max(from, Math.min(to, directory));
            if (to - from > Integer.MAX_VALUE - 8) throw new IOException("damaged zip");
            byte[] block = source.read(from, (int) (to - from));
            for (; i < j; i++) each.file(sorted.get(i), unpack(sorted.get(i), block, (int) (sorted.get(i).at - from)));
        }
    }

    /** At most: the name and the extra field of the local header, whose length only that header tells. */
    private static long end(Entry e) { return e.at + 30 + ROOT.length() + e.name.length() * 3L + 1024 + e.packed; }

    private static byte[] unpack(Entry e, byte[] block, int at) throws IOException {
        ByteBuffer b = wrap(block);
        if (at + 30 > block.length || b.getInt(at) != LOCAL) throw new IOException("damaged zip: " + e.name);
        int start = at + 30 + (b.getShort(at + 26) & 0xffff) + (b.getShort(at + 28) & 0xffff);
        if (start + (long) e.packed > block.length) throw new IOException("damaged zip: " + e.name);
        byte[] out = new byte[e.size];
        if (e.method == 0 && e.packed == e.size) System.arraycopy(block, start, out, 0, e.size);
        else if (e.method == 8) {
            Inflater inflater = new Inflater(true);
            try {
                inflater.setInput(block, start, e.packed);
                int done = 0;
                while (done < e.size) {
                    int n = inflater.inflate(out, done, e.size - done);
                    if (n == 0) throw new IOException("damaged: " + e.name);
                    done += n;
                }
            } catch (java.util.zip.DataFormatException x) {
                throw new IOException("damaged: " + e.name, x);
            } finally {
                inflater.end();
            }
        } else throw new IOException("damaged zip: " + e.name);
        CRC32 crc = new CRC32();
        crc.update(out);
        if ((int) crc.getValue() != e.crc) throw new IOException("damaged: " + e.name);
        return out;
    }

    private static ByteBuffer wrap(byte[] b) { return ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN); }

    static Source file(File file) throws IOException {
        RandomAccessFile f = new RandomAccessFile(file, "r");
        return new Source() {
            @Override public long size() throws IOException { return f.length(); }
            @Override public byte[] read(long at, int count) throws IOException {
                if (at < 0 || count > f.length() - at) throw new IOException("cut short");
                byte[] b = new byte[count];
                f.seek(at);
                f.readFully(b);
                return b;
            }
            @Override public void close() throws IOException { f.close(); }
        };
    }

    /** A link to the pack; the "share" link of MEGA works as it is. */
    static Source link(String link) throws IOException {
        java.util.regex.Matcher mega = java.util.regex.Pattern.compile("^https://(?:www\\.)?mega\\.nz/file/([\\w-]{8})#([\\w-]{43})").matcher(link);
        if (mega.find()) return mega(MEGA, mega.group(1), mega.group(2));
        return web(link);
    }

    private static final String MEGA = "https://g.api.mega.co.nz/cs?id=1";

    /** A file of MEGA: its address is asked for, and what comes is AES-CTR with the key that is in the link. */
    static Source mega(String api, String id, String key) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(api).openConnection();
        String answer;
        try {
            c.setConnectTimeout(8000);
            c.setReadTimeout(30000);
            c.setDoOutput(true);
            c.setRequestProperty("Content-Type", "application/json");
            c.getOutputStream().write(("[{\"a\":\"g\",\"g\":1,\"ssl\":2,\"p\":\"" + id + "\"}]").getBytes(StandardCharsets.UTF_8));
            java.util.Scanner in = new java.util.Scanner(c.getInputStream(), "UTF-8").useDelimiter("\\A");
            answer = in.hasNext() ? in.next() : "";
        } finally { c.disconnect(); }
        java.util.regex.Matcher url = java.util.regex.Pattern.compile("\"g\":\"(http[^\"]+)\"").matcher(answer);
        if (!url.find()) throw new IOException("MEGA does not give the file: " + answer.substring(0, Math.min(60, answer.length())));
        Source raw = web(url.group(1).replace("\\/", "/"));
        ByteBuffer k = ByteBuffer.wrap(java.util.Base64.getUrlDecoder().decode(key));
        byte[] aes = new byte[16];
        for (int i = 0; i < 16; i++) aes[i] = (byte) (k.get(i) ^ k.get(i + 16));
        return new Source() {
            @Override public long size() throws IOException { return raw.size(); }
            @Override public byte[] read(long at, int count) throws IOException {
                int skip = (int) (at % 16);
                byte[] data = raw.read(at, count), padded = new byte[skip + count];
                System.arraycopy(data, 0, padded, skip, count);
                ByteBuffer counter = ByteBuffer.allocate(16).putLong(k.getLong(16)).putLong(at / 16);
                try {
                    javax.crypto.Cipher cipher = javax.crypto.Cipher.getInstance("AES/CTR/NoPadding");
                    cipher.init(javax.crypto.Cipher.DECRYPT_MODE, new javax.crypto.spec.SecretKeySpec(aes, "AES"),
                        new javax.crypto.spec.IvParameterSpec(counter.array()));
                    return java.util.Arrays.copyOfRange(cipher.doFinal(padded), skip, skip + count);
                } catch (java.security.GeneralSecurityException e) { throw new IOException(e); }
            }
        };
    }

    private static Source web(String url) {
        return new Source() {
            long size = -1;

            @Override public long size() throws IOException {
                if (size < 0) read(0, 1);
                return size;
            }

            @Override public byte[] read(long at, int count) throws IOException {
                if (count == 0) return new byte[0];
                for (int attempt = 1; ; attempt++) {
                    try { return once(at, count); }
                    catch (IOException e) {
                        if (attempt == 4 || size < 0) throw e;  // the first answer: no connection is known at once
                        try { Thread.sleep(1500L * attempt); } catch (InterruptedException x) { throw new IOException(x); }
                    }
                }
            }

            private byte[] once(long at, int count) throws IOException {
                HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
                try {
                    c.setConnectTimeout(8000);
                    c.setReadTimeout(30000);
                    c.setRequestProperty("Range", "bytes=" + at + "-" + (at + count - 1));
                    c.setRequestProperty("Accept-Encoding", "identity");
                    int code = c.getResponseCode();
                    String range = c.getHeaderField("Content-Range");
                    if (code != 206 || range == null) throw new IOException("the link does not give the file (" + code + ")");
                    long total = Long.parseLong(range.substring(range.indexOf('/') + 1).trim());
                    if (size >= 0 && total != size) throw new IOException("the pack changed while downloading");
                    size = total;
                    byte[] b = new byte[count];
                    try (InputStream in = c.getInputStream()) {
                        for (int done = 0; done < count; ) {
                            int n = in.read(b, done, count - done);
                            if (n < 0) throw new IOException("connection lost");
                            done += n;
                        }
                    }
                    return b;
                } finally { c.disconnect(); }
            }
        };
    }
}
