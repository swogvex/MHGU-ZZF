<div align="center">

# Install

**English** · [Español](INSTALL.es.md)

</div>

> [!NOTE]
> This guide is for ZZF from 0.5.0, which stands alone: it does **not** use Definitive Edition. Still on 0.1.0? It has [its own guide](https://github.com/swogvex/MHGU-ZZF/blob/v0.1.0/INSTALL.md).

```mermaid
flowchart LR
  A["Your MHGU 1.4.0"] --> B["1 · MHGU Recomp"] --> C["2 · Your player files"] --> D["3 · ZZF"]
  classDef next fill:#0b3a5c,stroke:#58a6ff,color:#fff
  class D next
```

## Before you start

These are the steps for Windows. On a phone or tablet, go to [Android](#android).

- [ ] Windows 10 or 11, 64-bit, with a GPU that supports Vulkan 1.2.
- [ ] Your **own** copy of Monster Hunter Generations Ultimate with the **1.4.0** update.
- [ ] A backup of your whole `save_0` folder ([where it is](#use-another-save)). Keep it outside the game folders.
- [ ] **No Definitive Edition.** They never run together: use one or the other.

## 1. MHGU Recomp

1. Download the release named in [COMPATIBILITY.md](COMPATIBILITY.md) from [MHGU Recomp](https://github.com/morerokk/MHGURecomp/releases) and extract it to a folder of your choice.
2. Extract `exefs` and `romfs` from **your** game with the 1.4.0 update applied (Recomp's README explains it; on Ryujinx: right-click the game, *Extract Data*).
3. Put them in Recomp's `data` folder: `data\exefs\main` and `data\romfs\nativeNX\…` (about 35,500 files, 12.3 GB).
4. Start `mhgurecomp.exe` once. If it reaches the title screen, the base works.

**The free DLC is included.** Recomp's download brings the event and challenge quests, item packs and Palicoes in its `bonus` folder and copies them into your save, from the second start on, if the save has none yet. There is nothing to add: just keep that folder and `BonusContent = On`.

<details>
<summary><b>Tip: keep updates under control</b></summary>

In `mhgurecomp.ini`, `Updates = Off` stops automatic updates. ZZF says in [COMPATIBILITY.md](COMPATIBILITY.md) which Recomp version it was tested with.
</details>

<details>
<summary><b>Change the language</b></summary>

In the game's main menu: *Options*, *Language Selection*. MHGU has English, French, Spanish, German, Italian, and Traditional and Simplified Chinese; ZZF's texts always follow it.

If a language shows the wrong text (Portuguese under *English*, for example), the copy of the game holds a fan translation that replaced it. ZZF never changes the game's own texts: extract `romfs` again from an untouched copy.
</details>

## 2. Your player files

ZZF's weapons, styles and monsters need files that belong to Capcom or to other authors, so **the ZZF zip does not include them**. They go in a folder called `player-files`.

There are two ways to get them:

- **Make them** with a few tools, from your own game and the mods they come from: [step by step](#make-the-player-files-yourself).
- **Find them on the files page**, for anyone who feels lazy, or cannot find or make them: [ZZF Hunting Legacy](https://zzf-hunting-legacy.vercel.app/). Its password is on [ZZF's Discord](https://discord.gg/Gqjgq5bZWg).

Then:

1. Extract the whole ZZF zip into a new folder, not inside `mods\`.
2. Put the `player-files` folder next to `INSTALL-ZZF.bat`. Inside it there is only a `romfs` folder.

You need these files only once: updates reuse the ones already installed, and the release notes say when a version needs new ones.

### Make the player files yourself

[`player-files.sha256`](installer/player-files.sha256) lists every file and its path. You need [Python](https://www.python.org/downloads/) 3.12 or later and this repository (*Code*, *Download ZIP*); run the commands in its `tools` folder.

- **Weapon types, Extreme styles, Voljang, Howling Zinogre, Doragyurosu and Varusaburosu:** the plugins and files of [mhgu-mods](https://github.com/super-wzk/mhgu-mods), commit `bb7437a` (its `docs/build.md`, in Chinese, explains how to build them). ZZF's own builds of them also carry mhgu-mods' fixes up to 1 January 2027 and changes that ZZF has not published yet: **built from that commit alone, these plugins, the weapons' `arc/frontier` files and the archives of Howling Zinogre and Varusaburosu do not pass the check.**
- **Voljang's texts, rewards, health and G Rank attack, the thin pieces of Voljang and Howling Zinogre on both sides, and the sounds of Voljang, Howling Zinogre and Doragyurosu playing together:** `python prepare_voljang.py <mhgu-mods' nativeNX folder> <player-files nativeNX folder>`.
- **Voljang's and Doragyurosu's entrances:** `python add_entrances.py <mhgu-mods' nativeNX folder> <player-files nativeNX folder>`.
- **Doragyurosu's awake aura**, solid black without this: it needs `python -m pip install numpy==2.5.5`, and runs after `prepare_voljang.py`, on the file that one leaves in player-files: `python fix_aura.py <player-files nativeNX folder>/arc/enemy/em110_09.arc <the same file>`.
- **Tonfa and Magnet Spike models:** 403JT's [Magnet Spike + Tonfa](https://github.com/403JT/MHGURecomp-Magnet-Spike) v0.5.2. Run `python fix_weapon_models.py <403JT's folder> <player-files folder>` once for `arc\weapon\tf01` and once for `arc\weapon\w05`.
- **Quests:** the same command also makes Howling Zinogre's, Doragyurosu's and Varusaburosu's own quests, the hunts with several monsters and the one in the volcanic arena.
- **The fourteen Frontier maps, Volja Kaldera, Howling Boltaxe, Dark Thunder Reaper, Ember Shackles, Autumn Dream Fan, Curled Bristletail, Riven Glacier, Waking Peak, Rosen Dorn, Kaktus Dorn, Perle Dorn, Horns of Zero, Frozen Pyre, Ember Bastion, Call of the Mountain and Skylight Halberd:** extract the ZZF zip and double-click `MAKE-PLAYER-FILES.bat`. It asks for your MHGU Recomp folder and your Monster Hunter Frontier folder (the one with `dat`, or with `Client` inside), only reads them, and leaves the files, already checked, in `player-files`. The maps need your own Frontier client; the sixteen Accel Axes do not: press Enter without a folder to make only them. Updating with `UPDATE-ZZF.bat`? Copy that `player-files` folder next to `mhgurecomp.exe` first.
- **Inagami, Hyujikiki, Toa Tesukatora and Keoaruboru, the three Espinas, and Disufiroa:** they start from three packs of converted files that are not ZZF's and that ZZF cannot publish, one for the first four, one for the Espinas and one for Disufiroa. With each pack, copy to player-files its files that the list names, run `python prepare_four.py <the pack's nativeNX folder> <player-files nativeNX folder> <new folder>`, which makes their quests, texts and rewards, and copy the new folder over player-files. Disufiroa's pack also makes Elzelion's quests and corrects the sounds of both: have `arc/enemy/em166_00.arc` in player-files first. It needs one more step for World's End, once `MAKE-PLAYER-FILES.bat` has made the maps: `python prepare_disufiroa.py <the pack's nativeNX folder> <player-files nativeNX folder> <new folder>`, copied over player-files too. The rest of Elzelion's own files have no such tool, nor have Shen Gaoren's, Yama Tsukami's and Zerureusu's, except for their maps and Accel Axes: their code is in `sdk/zzf.patch` and `sdk/zerureusu.patch`. Without all this, use the files page.
- **The monsters' gear:** your own models, turned into game archives with ZZF's [model converter](converter/README.md).

## 3. ZZF

Close the game. Double-click `INSTALL-ZZF.bat` and, when it asks, paste the MHGU Recomp folder (the one with `mhgurecomp.exe`). The installer:

- checks that no player file is missing, and names the ones that are not the version ZZF was tested with;
- puts ZZF and your player files into `mods\MHGU-ZZF`, one folder, and makes it the last line of `mods\load_order.txt`, the other mods keeping their order;
- takes 403JT's `Magnet-Spike` mod out, asking first: it adds the same weapons another way, so the two cannot run together. **Before you say yes**, with that mod still installed, equip a base-game weapon, clear the equipment sets that use its weapons, sell those weapons, save and back up your save;
- keeps what it replaces in `zzf-backups\<date-time>`, next to `mhgurecomp.exe`; you can delete it once the game works;
- stops, changing nothing, if the game is running, Definitive Edition is installed or a player file is missing, and puts everything back if a step fails halfway.

To play, open `mhgurecomp.exe`. To check that ZZF is on, close the game and open `log.txt`. Look for this line:

```text
[forge] [INFO] zzf: <version> on
```

If there is no `zzf:` line at all, ZZF did not load: check the folder name and its line in `load_order.txt`.

## Coming from Definitive Edition

1. Back up your save.
2. Unequip Definitive Edition's armour and weapons before you remove it: [its README](https://github.com/Scrimas/MHGU-Definitive-Edition#install) warns that the game crashes otherwise.
3. Remove the `MHGU Definitive Edition` folder and its line in `load_order.txt`, and the old `MHGU-DE-ZZF` folder if you had ZZF 0.1.0.
4. Install ZZF as above. Definitive Edition's monsters, items and gear are not part of ZZF.

## Update

Close the game and double-click `UPDATE-ZZF.bat`, which the installer leaves next to `mhgurecomp.exe`. It downloads only ZZF's new version, checks it and installs it. Your save, the game and your player files stay as they are, and the old version is kept in `zzf-backups`. Did you add models of your own to `MHGU-ZZF`? Copy them back from there.

Read the release notes first: they say if the version needs another Recomp or new player files. New player files go in a `player-files` folder next to `mhgurecomp.exe`; if they are missing or old, the updater stops, lists them and changes nothing. If you make your own player files, keep your copies there for every update.

> [!IMPORTANT]
> - **From 0.7.0 or older: you need the new player files** (twelve monsters, ten maps, their quests and gear, and some changed files). Put the new `player-files` folder in place first, then open `UPDATE-ZZF.bat`.
> - **From 0.6.0 or older**, update MHGU Recomp to the version in [COMPATIBILITY.md](COMPATIBILITY.md) too: `mhgurecomp-updater.exe` does it and keeps your `mods` and `data` folders. If `mhgurecomp.ini` says `Updates = Off`, change it to `Ask` first: with `Off` it only starts the game.

**Was an update cut off halfway** (a power cut, a closed window)? Do not start the game yet: update by hand first, as below.

You can also update by hand: extract the new zip into a new folder and run its `INSTALL-ZZF.bat`.

## Android

**ZZF's own app** installs, updates, repairs and removes ZZF. No PC and no folders to look for.

**You need:** the game (MHGU 1.4.0) already opening on your phone with [MHGU Recomp](https://github.com/morerokk/MHGURecomp#android) or [khorne's GU Native](https://github.com/khorne-hub/gu-native), Wi-Fi and about 2 GB free.

1. **khorne's GU Native only, before ZZF:** in the game, gear icon > *System > Your game > Save folder > Use khorne-ports (sync)*. Already playing ZZF there? Skip this step and read [where the files are](#android) first.
2. Download **`ZZF.apk`** from the [latest release](https://github.com/swogvex/MHGU-ZZF/releases/latest) and open it. If the phone asks, allow apps from that source.
3. Open the app and tap **Give permission**. Then connect it: *Connect the app* on the [files page](#2-your-player-files), or copy ZZF's link there and use *Options and help > Paste ZZF's link*.
4. Close the game completely and tap **Install ZZF**. When it ends, the same golden button opens the game.

**Update:** paste the link of the new version, close the game and tap **Update**. It downloads only what changed and never touches your save.

| In *Options and help* | For |
|---|---|
| **Export / Import whole save** | A copy of your hunters **and** your ZZF gear, in `Documents/ZZF-partidas`. The game's own *Export save* leaves ZZF gear out |
| **My files** | Where your save, copies and logs are |
| **Repair ZZF**, **Play with ZZF alone** | If the game fails, or another mod gets in the way |
| **Remove ZZF** | See [UNINSTALL.md](UNINSTALL.md) |

<details>
<summary><b>Where the files are</b></summary>

| | Save | Copies | Logs |
|---|---|---|---|
| **ZZF app** | | `Documents/ZZF-partidas` | |
| **khorne's GU Native** | `khorne-ports/MHGU` | `Documents/MHGU/backups` | `Documents/MHGU/logs` |
| **MHGU Recomp** | `save/save_0`, in the folder you chose | `save/backups` (without ZZF gear) | `log.txt` and `crash-log.txt`, in that folder |

Already playing ZZF on khorne's **without** *Use khorne-ports*? Do not turn it on directly: it would leave your ZZF gear out. Export with ZZF's app first, then import that copy.
</details>

<details>
<summary><b>By hand, without the app</b></summary>

Install or update ZZF on a PC and copy the finished `mods/MHGU-ZZF` folder, whole, into the `mods` folder of your Recomp (beside `exefs` and `romfs`). Close the game and copy your save first; delete the old `MHGU-ZZF` before you copy the new one, and do not open the game in between.
</details>

**Something failed?** Do not open the game again. Hold the game's icon, choose *Share log* and send it with your phone's model ([where to ask](SUPPORT.md)).

## Use another save

MHGU keeps its save in `save_0`, by default in `%APPDATA%\MHGURecomp\save\save_0` (paste that path into Explorer's address bar). To use another one:

1. Close the game and copy the whole `save_0` folder somewhere safe. Recomp's own backups keep only `system` and `system_backup`, not ZZF's files.
2. Put the two files of the other save, `system` and `system_backup`, in `save_0`. Both must come from the same save, of MHGU 1.4.0 for Switch or Recomp.
3. Move every `mhgu-sdk-*` file out of `save_0`: they belong to the save you replaced. If the other save was played with ZZF, put its own `mhgu-sdk-*` files there.

## Something went wrong?

See [SUPPORT.md](SUPPORT.md). Include your `log.txt` when you report a problem.
