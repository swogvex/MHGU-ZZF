# Third-party notices

ZZF is released under [GPL-3.0-or-later](LICENSE). It relies on, or learns from, the projects below. When ZZF includes something from one of them, the file keeps its original notice and this page says which files.

| Project | Licence | How ZZF uses it | Code included |
|---|---|---|:-:|
| [mhgu-mods](https://github.com/super-wzk/mhgu-mods) by super-wzk and contributors | MIT (its Accel Axe: MIT, Copyright (c) 2026 knivesphere) | The base ZZF is built on: its SDK and weapon plugins run the Magnet Spike, Tonfa, Accel Axe and Extreme styles. The player builds the weapon plugins, and ZZF's installer changes six numbers in the installed Accel Axe and the way its back blast flies; ZZF ships its own build of the SDK | Yes: `sdk/zzf.patch` changes its SDK (the order of the equipment box is its own later fix, commit 0f76432b) and its maps plugin, and the release zip holds the results, `mhgu-sdk.nro` and `frontier_maps.nro` (`tools/build_sdk.py`); `content/style/text.json` follows its style manuals, translated and rewritten; `content/equipment/weapon/` holds its weapon tables (`plugins/magnet-spike`, `plugins/tonfa`, `plugins/accel-axe`, commit bb7437a) with ZZF's own English and Spanish text; `voljang.json` in `content/item/` and `content/quest/` starts from the tables of its `plugins/em111-voljang`: numbers, icons, unlocks and most Chinese names; `content/monster_reward/howling_zinogre.json` starts from the one of `plugins/em057_11-howling-zinogre` |
| [MHGU Definitive Edition](https://github.com/Scrimas/MHGU-Definitive-Edition) | GPL-3.0-or-later | Required base of ZZF 0.1.0; ZZF no longer uses it | Yes: `plugin/src/title.c` (its `module/title.c` and the rGUI vtable copy of `module/wystone_ui.c`); `tools/make_title.py` (texture encoder trimmed from its `tools/tex.py`) |
| [Magnet Spike + Tonfa](https://github.com/403JT/MHGURecomp-Magnet-Spike) | GPL-3.0 | Required by ZZF 0.1.0. Now its plugin is not used; the player takes the models of ZZF's own Tonfas and Magnet Spikes from it | Names only: the English names of most Tonfas in `content/equipment/weapon/w17/frontier_tonfa.json`; no model |
| [MHGU Recomp](https://github.com/morerokk/MHGURecomp) | MIT | The PC port ZZF runs on | No |
| [Forge](https://github.com/Fexty12573/forge) | MIT | Plugin API: `plugin/src/forge_api.h` restates the few Forge 2.0.0 declarations ZZF uses | Declarations only |
| [mhgu-forge](https://github.com/Fexty12573/forge-rs) crates 1.5.0, and serde, serde_json, itoa, memchr, zmij and log | MIT (serde, serde_json, itoa and log also Apache-2.0; memchr also Unlicense) | Rust libraries linked into `mhgu-sdk.nro` | In the release zip only |
| [mhgu-mods](https://github.com/super-wzk/mhgu-mods)' `mhgu-resource` crate, and glam, half, png, flate2, crc32fast, fdeflate, miniz_oxide, adler2, simd-adler32, zlib-rs, serde_json, serde_core, itoa, memchr, zmij, anyhow, bitflags, cfg-if and zerocopy | MIT (zlib-rs: zlib; all but simd-adler32 and zmij also under another licence) | Rust libraries linked into the model converter, `zzf-convert.exe` (`converter/Cargo.lock` has the versions) | In the release zip only |
| mhgu-mods' `mhfz-stage-port` and `mhfz-resource`, and lewton, ogg, byteorder, tinyvec, glam, half, png, flate2, crc32fast, fdeflate, miniz_oxide, adler2, simd-adler32, anyhow, bitflags, cfg-if and zerocopy | MIT (ogg: BSD-3-Clause; all but simd-adler32, ogg and mhgu-mods' also under another licence) | The program that makes the four Frontier maps on the player's PC, `zzf-maps.exe` (`sdk/zzf.patch` has ZZF's changes) | In the release zip only |
| [MHGU Gathering Map](https://github.com/lick-mee/mhgu-gathering-map) | MIT | Reference for building a Forge plugin as an NRO; ZZF's start code, linker script and converter are its own | No |
| [ReFrontier](https://github.com/Houmgaor/ReFrontier) | MIT | Run by the player to read Frontier files | No |
| [MHFrontier Blender Add-on](https://github.com/Houmgaor/MHFrontier-Blender-Addon) | GPL-3.0 | Run by the player to read Frontier models and motions | No |
| [Monster Hunter Frontier Patterns](https://github.com/var-username/Monster-Hunter-Frontier-Patterns) | LGPL-3.0 | Reference for Frontier file layouts | No |
| [MHGU Modding wiki](https://github.com/RTHKKona/MHGU-Modding/wiki) | See the wiki | Reference for MHGU files and IDs | No |

## mhgu-mods licence

The SDK, its patch, the control lists, the weapon tables and Voljang's tables above are under this licence; for the Accel Axe table the copyright line is "Copyright (c) 2026 knivesphere (Bilibili)".

```text
MIT License

Copyright (c) 2026 super-wzk and mhgu-mods contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

Scope

This license covers the project's original code and documentation. It excludes
all game assets, including extracted, converted, or embedded game assets.
Rights to those assets remain with CAPCOM and their respective owners.
Third-party materials retain their original copyright notices and licenses.
```

## Rust libraries in mhgu-sdk.nro and frontier_maps.nro

The same MIT permission notice as above covers them, with these copyright lines: mhgu-forge, Copyright (c) Fexty12573 and contributors; serde and serde_json, Copyright (c) Erick Tryzelaar and David Tolnay; itoa and zmij, Copyright (c) David Tolnay; memchr, Copyright (c) 2015 Andrew Gallant; log, Copyright (c) The Rust Project Developers. Rust's own `core` and `alloc` libraries: MIT or Apache-2.0, Copyright (c) The Rust Project Contributors.

## Rust libraries in zzf-convert.exe

The same MIT permission notice covers them, with these copyright lines: mhgu-resource, Copyright (c) 2026 super-wzk and mhgu-mods contributors; glam, Copyright (c) 2020 Cameron Hart; half, Copyright (c) Kathryn Long; png and fdeflate, Copyright (c) The image-rs Developers; flate2, bitflags and cfg-if, Copyright (c) Alex Crichton and The Rust Project Developers; crc32fast, Copyright (c) Sam Rijs, Alex Crichton and contributors; miniz_oxide, Copyright (c) Frommi and oyvindln; adler2, Copyright (c) Jonas Schievink and oyvindln; simd-adler32, Copyright (c) Marvin Countryman; serde_json and serde_core, Copyright (c) Erick Tryzelaar and David Tolnay; itoa, anyhow and zmij, Copyright (c) David Tolnay; memchr, Copyright (c) 2015 Andrew Gallant; zerocopy, Copyright (c) The Fuchsia Authors. zlib-rs is under the zlib licence, Copyright (c) Trifecta Tech Foundation: it comes "as-is", without any warranty. Rust's own standard library: MIT or Apache-2.0, Copyright (c) The Rust Project Contributors.

## Rust libraries in zzf-maps.exe

The same MIT permission notice covers mhfz-stage-port and mhfz-resource, Copyright (c) 2026 super-wzk and mhgu-mods contributors; lewton, Copyright (c) 2016 est31 and contributors; byteorder, Copyright (c) 2015 Andrew Gallant; and tinyvec, Copyright (c) 2019 Daniel "Lokathor" Gee. The others are those of zzf-convert.exe, above. ogg is under the BSD 3-clause licence:

Copyright (c) 2016-2017 est31 and contributors. Copyright (c) 2002-2015 Xiph.org Foundation.

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:

- Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.
- Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.
- Neither the name of the Xiph.org Foundation nor the names of its contributors may be used to endorse or promote products derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE FOUNDATION OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

## Art and trademarks

The title art in `assets/branding/` is a fan design made for ZZF; the title screen background (`title-background.png`) was made with an image generator (ChatGPT), and so were the monster icons in `assets/monsters/`. The thirteen Accel Axes in `converter/axes/` were modelled and painted for ZZF and are under its licence. "Monster Hunter" and the game names are trademarks of Capcom. Game data and assets of any Capcom game are not covered by ZZF's licence and are never distributed here.
