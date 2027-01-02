<div align="center">

# Compatibility

**English** · [Español](COMPATIBILITY.es.md)

</div>

ZZF adds to the game and never replaces a base-game file. It stands alone: it does not use Definitive Edition and is not compatible with it. Clashes come from two mods taking the same free spot: the same ID, table row, stage folder, menu row or code bytes. This page lists what ZZF needs and what it stays clear of.

## Tested versions

| Piece | Version | Status |
|---|---|:-:|
| MHGU | 1.4.0, build `FB08F1D20FD1204FE7070672777F869B` | ![required](https://img.shields.io/badge/-required-c0392b?style=flat-square) |
| MHGU Recomp | 0.24.2 (one full hunt also passed on 0.25.6) | ![tested](https://img.shields.io/badge/-test%20bench-f5b93a?style=flat-square) |
| Player files | the 1568 files that ZZF cannot include ([INSTALL.md](INSTALL.md), section 2); SHA-256 in [`player-files.sha256`](installer/player-files.sha256) | ![required](https://img.shields.io/badge/-required-c0392b?style=flat-square) |
| GU Native (khorne), Android | 1.2.1, with ZZF's app 1.1.0 | ![tested](https://img.shields.io/badge/-simulated%20phone-f5b93a?style=flat-square) |
| MHGU SDK | mhgu-mods `bb7437a` with ZZF's changes (`sdk/zzf.patch`), in the ZZF zip | ![required](https://img.shields.io/badge/-required-c0392b?style=flat-square) |
| Magnet Spike + Tonfa (403JT) | any | ![not compatible](https://img.shields.io/badge/-not%20compatible-555?style=flat-square) |
| MHGU Definitive Edition | any | ![not compatible](https://img.shields.io/badge/-not%20compatible-555?style=flat-square) |

ZZF stays on these versions on purpose: it moves to a newer one only after testing it. In `log.txt`, look for:

- `zzf: <version> on`: ZZF is running.
- `zzf: title: ZZF's picture ready`: the Press A screen will show ZZF's title. If a `zzf: title:` line says the game's own title shows, another mod (or a Recomp change) got in the way: ZZF still runs, with the game's title. Report it with your `log.txt`.

**Never beside ZZF:** Definitive Edition, 403JT's Magnet Spike + Tonfa, or another copy of mhgu-mods' plugins. They change the same game code. The installer refuses the first and takes the second out.

**Online.** Everyone in a lobby needs the same Recomp and ZZF versions and the same player files. The maps and hunts new since 0.6.0 have not been played online yet: reports are welcome.

**Health of the monsters.** It is set for MHGU Recomp's default `HubHP = 1.5` (`[Village Quests]` in `mhgurecomp.ini`), which also applies to Fists of Fire, The Lion That Swallowed the Sun, Howling Zinogre's three quests alone, Doragyurosu's three and Varusaburosu's three. The Forge Beneath the Clouds, the hunts with two or three monsters and those of Inagami, Hyujikiki, Toa Tesukatora, Keoaruboru, the three Espinas, Elzelion, Disufiroa, Shen Gaoren, Yama Tsukami and Zerureusu do not depend on it. With another value, the monster has more or less health than intended; in a lobby, the host's value counts.

**Language.** The names, descriptions, control lists and hunt prompts of ZZF's weapons and styles are in every language MHGU has, and always follow the language of the save ([INSTALL.md](INSTALL.md)). French, German, Italian and Chinese have not been checked by native speakers yet. ZZF's `log.txt` lines are always English.

## What ZZF adds, and its numbers

| What | Numbers |
|---|---|
| Magnet Spike | weapon type 16, weapons 4097 and 4098, and ZZF's own in 50300 to 50399 |
| Tonfa | weapon type 17, weapons 4353 and 4354, and ZZF's own in 50000 to 50299 |
| Accel Axe | weapon type 18, weapons 4609 to 4611 and 4865 to 4867 |
| Voljang's gear | weapons 13530, 24735, 24741, 24750 and 24756, and ZZF's own Accel Axe 50400, armour sets 11877 and 11878 |
| Doragyurosu's gear | weapons 10921, 10922, 10942, 10943, 10956, 10959, 14855, 14858, 14887, 14890, 14914, 14917, 14997, 15000, 15035, 15038, 15054, 15057, 15090, 15093, 24300, 24690, 50404 and 50405, and ZZF's own Accel Axe 50402, armour sets 10634, 10635, 12117 and 12118 |
| Varusaburosu's gear | weapons 12922, 12927, 22813, 22818, 22823, 22828 and 25072, and ZZF's own Accel Axe 50403, armour sets 11656 and 11657 |
| Zinogre's gear | Tonfa 50170 and ZZF's own Accel Axe 50401 |
| Inagami's gear | weapons 13916, 13920, 15225, 15226, 15227, 15228, 15229, 15230, 15231, 15232, 15233, 15234, 15235, 15236, 26104, 26108, 26112 and 26960, and ZZF's own Accel Axe 50406, armour sets 11550, 11551, 11637 and 11638 |
| Hyujikiki's gear | weapons 13784, 13788, 15219, 15220, 15221, 15222, 15223, 15224, 25606 and 26944, and ZZF's own Accel Axe 50407, armour sets 11185 and 11186 |
| Toa Tesukatora's gear | weapons 15245, 15246, 15247 and 15248, and ZZF's own Accel Axe 50408, armour sets 11875 and 11876 |
| Keoaruboru's gear | weapons 15249, 15250, 15251 and 15252, and ZZF's own Accel Axe 50409, armour sets 11942 and 11943 |
| Espinas's gear | weapons 10188, 10191, 10194, 10852, 10855, 10858, 10861, 10864, 10867, 10870, 10873, 41501, 41502, 41503, 41504, 41505, 41506, 41507, 41508, 41509, 41510, 41511, 41512, 41513, 41514 and 50410, and ZZF's own Accel Axe 50413, armour sets 10403, 10404, 10405, 10406, 10407, 10408, 41601, 41602, 41603, 41604 and 41605 |
| Orange Espinas's gear | weapons 10241, 10248, 10975, 10987, 10998, 11006, 11043, 11050, 11058, 11066, 41515, 41516, 41517, 41518, 41519, 41520, 41521, 41522, 41523, 41524, 41525, 41526, 41527, 41528, 41529 and 50411, and ZZF's own Accel Axe 50414, armour sets 41606, 41607, 41608, 41609 and 41610 |
| White Espinas's gear | weapons 10758, 10760, 10762, 14085, 14088, 14091, 14094, 14097, 14100, 14103, 14106, 41530, 41531, 41532, 41533, 41534, 41535, 41536, 41537, 41538, 41539, 41540, 41541, 41542, 41543 and 50412, and ZZF's own Accel Axe 50415, armour sets 41611, 41612, 41613, 41614 and 41615 |
| Elzelion's gear | weapons 13859, 25872, 25873, 25874, 25875 and 25876, and ZZF's own Accel Axe 50417, armour sets 22084 and 22087 |
| Disufiroa's gear | weapons 11905, 19021, 19046, 19072, 21599 and 22840, and ZZF's own Accel Axe 50416, armour sets 14227 and 14230 |
| Shen Gaoren's gear | weapons 10101, 10316, 10720, 10877, 11018, 14109, 14113, 14394, 15899 and 16783, and ZZF's own Accel Axe 50418, armour sets 10216 and 10217 |
| Yama Tsukami's gear | weapons 10049, 10088, 10138, 10317, 10828, 14519, 14565, 14859, 15351, 15817 and 16423, and ZZF's own Accel Axe 50419, armour sets 10220 and 10221 |
| Zerureusu's gear | weapons 12092, 12097, 12102, 19685, 19686, 19687, 19688, 19689, 19690, 19691, 19708 and 21602, and ZZF's own Accel Axe 50420, armour sets 14860 and 14865 |
| Maps | 70 (Ancient Ruins), 71 (Fortress Ruins), 72 (volcanic arena), 73 (Great Forest Peak), 74 (Great Forest), 75 (Ancient Tower), 76 (World's End), 77 (Bamboo Forest), 78 (Highlands), 79 (Polar Sea), 80 (Interceptor Base), 81 (top of the Ancient Tower), 82 (the Fort) and 83 (the whole Ancient Tower) |
| Quests | 11000001 to 11000003, 11000007 to 11000009 and 11000011 to 11000015, and ZZF's own 11020011, 11020013 and 11020016 to 11020043, 11020045, 11020046 and 11020048 to 11020050; and 11021101, 11021102, 11021736, 11023318, 11025485, 11025884 and 11026043 |
| Extreme styles | styles 10 to 15: Great Sword, Dual Blades, Long Sword, Switch Axe, Sword & Shield, Gunlance |

Except for ZZF's own weapons, maps and quests and the gear of the monsters, these are mhgu-mods' numbers, so its saves and ZZF's agree on them. mhgu-mods alone does not know ZZF's own gear: do not play a save that has it without ZZF. Weapons and items are kept in the save folder in `mhgu-sdk-<slot>.json`, beside the game's save; the armour is in the game's own save, so remove ZZF with its [uninstaller](UNINSTALL.md).

## Not tested

**Android:** ZZF's app is tested on a simulated phone, with khorne's GU Native. The hunts of each version are tested only on Windows. Steps: [INSTALL.md](INSTALL.md#android).

Emulators, a real Switch, and mods other than the ones above. Reports are welcome: [open an issue](https://github.com/swogvex/MHGU-ZZF/issues/new?template=bug_report.yml) with your full mod list and `log.txt`.
