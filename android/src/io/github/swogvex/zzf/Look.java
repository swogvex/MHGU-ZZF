package io.github.swogvex.zzf;

import android.animation.ValueAnimator;
import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.LinearGradient;
import android.graphics.Matrix;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Shader;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.view.View;
import android.widget.Button;
import java.util.Random;

/** The app's own drawing: the hunt behind everything, the gold button and the gauge. */
final class Look {
    private static final int NIGHT = 0xff120d09, INK = 0xff241404;
    static final int LIGHT_GOLD = 0xffffdf8e;
    private static final int GOLD = 0xffe09a2f, EDGE = 0xfffff1c4, FIRE = 0xffff8a2b;

    private Look() {}

    private static float dp(Context c) { return c.getResources().getDisplayMetrics().density; }

    /** A bar with cut corners, like the game's own plates. */
    private static Path plate(float l, float t, float r, float b, float cut) {
        Path p = new Path();
        p.moveTo(l + cut, t);
        p.lineTo(r - cut, t);
        p.lineTo(r, (t + b) / 2);
        p.lineTo(r - cut, b);
        p.lineTo(l + cut, b);
        p.lineTo(l, (t + b) / 2);
        p.close();
        return p;
    }

    /** ZZF's title picture, breathing slowly, with embers; still when the phone has animations off. */
    static final class Scene extends View {
        private static final int EMBERS = 34;
        private static final float FOCUS = 0.405f;  // across the picture: between the monster's head and the hunter
        private final Bitmap art;
        private final Paint picture = new Paint(Paint.FILTER_BITMAP_FLAG), shade = new Paint(), ember = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Matrix place = new Matrix();
        private final float[][] embers = new float[EMBERS][5];  // across, start, speed, size, sway
        private final boolean moves = ValueAnimator.areAnimatorsEnabled();
        private final long start = System.nanoTime();
        private int words;

        Scene(Context c) {
            super(c);
            art = BitmapFactory.decodeResource(getResources(), getResources().getIdentifier("hunt", "drawable", c.getPackageName()));
            setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO);
            Random r = new Random(5);
            for (float[] e : embers) {
                e[0] = r.nextFloat();
                e[1] = r.nextFloat();
                e[2] = 0.03f + 0.05f * r.nextFloat();
                e[3] = (0.8f + 1.8f * r.nextFloat()) * dp(c);
                e[4] = r.nextFloat() * 6.28f;
            }
        }

        /** Where the words begin, upright: from there down the picture is dark enough to read on. */
        void wordsAt(int top) {
            words = top;
            shade(getWidth(), getHeight());
        }

        @Override protected void onSizeChanged(int w, int h, int ow, int oh) { shade(w, h); }

        private void shade(int w, int h) {
            if (w == 0 || h == 0) return;
            float at = Math.max(0.36f, Math.min(0.7f, (float) words / h));
            shade.setShader(h > w
                ? new LinearGradient(0, 0, 0, h, new int[] {NIGHT, 0x90120d09, 0x00120d09, 0x00120d09, 0xe0120d09, 0xfa120d09, NIGHT},
                    new float[] {0.06f, 0.14f, 0.22f, at - 0.13f, at + 0.03f, at + 0.16f, 1}, Shader.TileMode.CLAMP)
                : new LinearGradient(0, 0, w, 0, new int[] {0x30120d09, 0x00120d09, 0xd8120d09, 0xf4120d09}, new float[] {0, 0.28f, 0.52f, 0.7f}, Shader.TileMode.CLAMP));
        }

        @Override protected void onDraw(Canvas canvas) {
            float w = getWidth(), h = getHeight(), time = moves ? (System.nanoTime() - start) / 1e9f : 0;
            canvas.drawColor(NIGHT);
            // upright, the picture takes the upper part; lying down, the whole screen
            float tall = h > w ? h * 0.70f : h, top = h > w ? h * 0.06f : 0;
            float scale = Math.max(w / art.getWidth(), tall / art.getHeight()) * (1.03f + 0.03f * (float) Math.sin(time * 0.25));
            float x = Math.min(0, Math.max(w - art.getWidth() * scale, (h > w ? w / 2 : w * 0.3f) - art.getWidth() * scale * FOCUS));
            place.setScale(scale, scale);
            place.postTranslate(x, top + (tall - art.getHeight() * scale) / 2);
            canvas.drawBitmap(art, place, picture);
            canvas.drawRect(0, 0, w, h, shade);
            for (float[] e : embers) {
                float life = (e[1] + time * e[2]) % 1;
                float fade = (float) Math.sin(life * Math.PI);
                ember.setColor(FIRE);
                float px = (e[0] + 0.03f * (float) Math.sin(time * 0.8 + e[4])) * w, py = h * (1.02f - 0.8f * life);
                ember.setAlpha((int) (50 * fade));
                canvas.drawCircle(px, py, e[3] * 2.6f, ember);
                ember.setColor(LIGHT_GOLD);
                ember.setAlpha((int) (230 * fade));
                canvas.drawCircle(px, py, e[3] * 0.7f, ember);
            }
            if (moves) postInvalidateDelayed(33);
        }
    }

    /** A menu or a question, in the app's colours. */
    static void dress(android.app.AlertDialog d) {
        float dp = dp(d.getContext());
        android.graphics.drawable.GradientDrawable box = new android.graphics.drawable.GradientDrawable();
        box.setColor(0xf51c140d);
        box.setStroke((int) (1.5f * dp), GOLD);
        box.setCornerRadius(4 * dp);
        d.setOnShowListener(x -> { for (int b = -3; b < 0; b++) d.getButton(b).setTextColor(LIGHT_GOLD); });
        d.getWindow().setBackgroundDrawable(new android.graphics.drawable.InsetDrawable(box, (int) (16 * dp)));
        d.show();
    }

    static Button button(Context c) {
        Button b = new Button(c);
        float dp = dp(c);
        b.setAllCaps(false);
        b.setTextSize(20);
        b.setTypeface(Typeface.create(Typeface.SERIF, Typeface.BOLD));
        b.setTextColor(INK);
        b.setMinHeight((int) (66 * dp));
        b.setPadding((int) (30 * dp), (int) (12 * dp), (int) (30 * dp), (int) (12 * dp));
        b.setStateListAnimator(null);
        b.setBackground(new Plate(dp));
        return b;
    }

    private static final class Plate extends Drawable {
        private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final float dp;
        private boolean down, focused;

        Plate(float dp) { this.dp = dp; }

        @Override public void draw(Canvas canvas) {
            android.graphics.Rect r = getBounds();
            float cut = 18 * dp, in = 1.5f * dp;
            paint.setStyle(Paint.Style.FILL);
            paint.setColor(NIGHT);  // opaque: a shader keeps the last colour's alpha
            paint.setShader(new LinearGradient(0, r.top, 0, r.bottom, down ? GOLD : LIGHT_GOLD, down ? 0xffb97718 : GOLD, Shader.TileMode.CLAMP));
            canvas.drawPath(plate(r.left + in, r.top + in, r.right - in, r.bottom - in, cut), paint);
            paint.setShader(null);
            paint.setStyle(Paint.Style.STROKE);
            paint.setColor(focused ? 0xffffffff : EDGE);
            paint.setStrokeWidth((focused ? 3 : 1.5f) * dp);
            canvas.drawPath(plate(r.left + in, r.top + in, r.right - in, r.bottom - in, cut), paint);
            paint.setColor(0x66401f00);
            paint.setStrokeWidth(dp);
            float edge = 5 * dp;
            canvas.drawPath(plate(r.left + edge * 1.6f, r.top + edge, r.right - edge * 1.6f, r.bottom - edge, cut * 0.9f), paint);
        }

        @Override public boolean isStateful() { return true; }
        @Override protected boolean onStateChange(int[] states) {
            down = focused = false;
            for (int s : states) {
                down |= s == android.R.attr.state_pressed;
                focused |= s == android.R.attr.state_focused;
            }
            invalidateSelf();
            return true;
        }
        @Override public void setAlpha(int alpha) {}
        @Override public void setColorFilter(android.graphics.ColorFilter filter) {}
        @Override public int getOpacity() { return android.graphics.PixelFormat.TRANSLUCENT; }
    }

    /** The progress, as a blade's sharpness: from red to purple, with a whetstone's sparks at its tip. */
    static final class Gauge extends View {
        private static final int[] COLORS = {0xffd0352b, 0xffe8782a, 0xfff1cf3a, 0xff58b947, 0xff3f7fe0, 0xfff3f0e6, 0xffa45be0};
        private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Random random = new Random();
        private final boolean moves = ValueAnimator.areAnimatorsEnabled();
        private float goal, shown;

        Gauge(Context c) { super(c); }

        /** 0 to 6: the colour the edge has now. */
        static int level(float part) { return Math.min(COLORS.length - 1, (int) (part * COLORS.length)); }

        void start(float part) { goal = shown = part; set(part); }

        void set(float part) {
            goal = Math.max(0, Math.min(1, part));
            if (!moves) shown = goal;
            setContentDescription((int) (goal * 100) + " %");
            invalidate();
        }

        @Override protected void onMeasure(int w, int h) { setMeasuredDimension(MeasureSpec.getSize(w), (int) (52 * dp(getContext()))); }

        /** A long blade: the guard on the left, the point on the right. */
        private static Path blade(float l, float t, float r, float b) {
            Path p = new Path();
            float h = b - t;
            p.moveTo(l, t + h * 0.18f);
            p.lineTo(r - h * 2.2f, t);
            p.quadTo(r - h * 0.8f, t + h * 0.05f, r, t + h * 0.62f);
            p.lineTo(r - h * 1.5f, b);
            p.lineTo(l, b - h * 0.1f);
            p.close();
            return p;
        }

        @Override protected void onDraw(Canvas canvas) {
            shown += (goal - shown) * 0.12f;
            float dp = dp(getContext()), w = getWidth(), h = getHeight();
            float left = 24 * dp, top = h / 2 - 13 * dp, bottom = h / 2 + 13 * dp, right = w - 2 * dp, tip = left + (right - left) * shown;
            Path blade = blade(left, top, right, bottom);
            paint.setStyle(Paint.Style.FILL);
            paint.setColor(0xe0140f0c);
            canvas.drawPath(blade, paint);
            canvas.save();
            canvas.clipPath(blade);
            float step = (right - left) / COLORS.length;
            for (int i = 0; i < COLORS.length && left + step * i < tip; i++) {
                paint.setColor(COLORS[i]);
                canvas.drawRect(left + step * i, top, Math.min(tip, left + step * (i + 1)), bottom, paint);
            }
            paint.setColor(0x4dffffff);  // light on the blade's back, shadow on its edge
            canvas.drawRect(left, top, tip, top + (bottom - top) * 0.4f, paint);
            paint.setColor(0x33000000);
            canvas.drawRect(left, bottom - (bottom - top) * 0.22f, tip, bottom, paint);
            canvas.restore();
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(1.6f * dp);
            paint.setColor(EDGE);
            canvas.drawPath(blade, paint);
            paint.setStyle(Paint.Style.FILL);  // the guard and the grip's end
            paint.setShader(new LinearGradient(0, 0, 0, h, LIGHT_GOLD, 0xff9a6016, Shader.TileMode.CLAMP));
            canvas.drawPath(plate(left - 6 * dp, h / 2 - 22 * dp, left + 5 * dp, h / 2 + 22 * dp, 4 * dp), paint);
            canvas.drawRect(5 * dp, h / 2 - 4 * dp, left - 5 * dp, h / 2 + 4 * dp, paint);
            canvas.drawCircle(5 * dp, h / 2, 5 * dp, paint);
            paint.setShader(null);
            if (!moves) return;
            if (shown > 0.005f && shown < 0.995f) {
                paint.setStrokeWidth(1.5f * dp);
                for (int i = 0; i < 9; i++) {
                    double angle = -Math.PI * random.nextDouble();
                    float far = (4 + 13 * random.nextFloat()) * dp, x = (float) Math.cos(angle), y = (float) Math.sin(angle);
                    paint.setColor(i % 3 == 0 ? 0xffffffff : i % 3 == 1 ? LIGHT_GOLD : FIRE);
                    canvas.drawLine(tip + x * far * 0.45f, h / 2 + y * far * 0.45f, tip + x * far, h / 2 + y * far, paint);
                }
            }
            if (isShown()) postInvalidateDelayed(33);
        }
    }
}
