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

- **Weapon types, Extreme styles, Voljang, Howling Zinogre, Doragyurosu and Varusaburosu:** the plugins and files of [mhgu-mods](https://github.com/super-wzk/mhgu-mods), commit `bb7437a` (its `docs/build.md`, in Chinese, explains how to build them). Varusaburosu also needs changes to it that ZZF has not published yet: built from that commit alone, his files do not pass the check. His plugin and archive have the fixes of commits `66af23a4` and `ffc72e55` too. The Extreme Long Sword plugin is commit `bc994a0` with the change to `battle.rs` of commit `f639ad86`.
- **Voljang's texts, rewards, health and G Rank attack, the thin pieces of Voljang and Howling Zinogre on both sides, and the sounds of Voljang, Howling Zinogre and Doragyurosu playing together:** `python prepare_voljang.py <mhgu-mods' nativeNX folder> <player-files nativeNX folder>`.
- **Voljang's and Doragyurosu's entrances:** `python add_entrances.py <mhgu-mods' nativeNX folder> <player-files nativeNX folder>`.
- **Doragyurosu's awake aura**, solid black without this: it needs `python -m pip install numpy==2.5.5`, and runs after `prepare_voljang.py`, on the file that one leaves in player-files: `python fix_aura.py <player-files nativeNX folder>/arc/enemy/em110_09.arc <the same file>`.
- **Tonfa and Magnet Spike models:** 403JT's [Magnet Spike + Tonfa](https://github.com/403JT/MHGURecomp-Magnet-Spike) v0.5.2. Run `python fix_weapon_models.py <403JT's folder> <player-files folder>` once for `arc\weapon\tf01` and once for `arc\weapon\w05`.
- **Quests:** the same command also makes Howling Zinogre's, Doragyurosu's and Varusaburosu's own quests, the hunts with several monsters and the one in the volcanic arena.
- **The fourteen Frontier maps, Volja Kaldera, Howling Boltaxe, Dark Thunder Reaper, Ember Shackles, Autumn Dream Fan, Curled Bristletail, Riven Glacier, Waking Peak, Rosen Dorn, Kaktus Dorn, Perle Dorn, Horns of Zero, Frozen Pyre, Ember Bastion and Call of the Mountain:** extract the ZZF zip and double-click `MAKE-PLAYER-FILES.bat`. It asks for your MHGU Recomp folder and your Monster Hunter Frontier folder (the one with `dat`, or with `Client` inside), only reads them, and leaves the files, already checked, in `player-files`. The maps need your own Frontier client; the fifteen Accel Axes do not: press Enter without a folder to make only them. Updating with `UPDATE-ZZF.bat`? Copy that `player-files` folder next to `mhgurecomp.exe` first.
- **Inagami, Hyujikiki, Toa Tesukatora and Keoaruboru, the three Espinas, and Disufiroa:** they start from three packs of converted files that are not ZZF's and that ZZF cannot publish, one for the first four, one for the Espinas and one for Disufiroa. With each pack, copy to player-files its files that the list names, run `python prepare_four.py <the pack's nativeNX folder> <player-files nativeNX folder> <new folder>`, which makes their quests, texts and rewards, and copy the new folder over player-files. Disufiroa's pack also makes Elzelion's quests and corrects the sounds of both: have `arc/enemy/em166_00.arc` in player-files first. It needs one more step for World's End, once `MAKE-PLAYER-FILES.bat` has made the maps: `python prepare_disufiroa.py <the pack's nativeNX folder> <player-files nativeNX folder> <new folder>`, copied over player-files too. The rest of Elzelion's own files have no such tool, nor have Shen Gaoren's and Yama Tsukami's, except for their maps and Accel Axes: their code is in `sdk/zzf.patch`. Without all this, use the files page.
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
> - **From 0.7.0 or older: you need the new player files** (eight more maps, nine monsters, their quests and gear, and some changed files). Put the new `player-files` folder in place first, then open `UPDATE-ZZF.bat`.
> - **From 0.6.0 or older**, update MHGU Recomp to the version in [COMPATIBILITY.md](COMPATIBILITY.md) too: `mhgurecomp-updater.exe` does it and keeps your `mods` and `data` folders. If `mhgurecomp.ini` says `Updates = Off`, change it to `Ask` first: with `Off` it only starts the game.

**Was an update cut off halfway** (a power cut, a closed window)? Do not start the game yet: update by hand first, as below.

You can also update by hand: extract the new zip into a new folder and run its `INSTALL-ZZF.bat`.

## Android

ZZF is made and tested on Windows, but players also run it on Android, on an MHGU Recomp app. The `.bat` files do not work there: you put ZZF's folder in place by hand.

**Before you start:** the game must already open on your phone or tablet without ZZF. Follow the guide of the app you use, such as [MHGU Recomp's](https://github.com/morerokk/MHGURecomp#android).

### 1. Get the whole `MHGU-ZZF` folder

It holds ZZF **and** the player files: 423 files in 0.7.0, about 190 MB. There are two ways:

- **Make it on a Windows PC:** install or update ZZF there, as above. The installer checks every file and leaves the folder ready in `mods\MHGU-ZZF`, inside your MHGU Recomp folder.
- **Take it ready-made:** the full download of the [files page](#2-your-player-files) already has it, in `Game/mods/MHGU-ZZF`.

Do not put the folder together by hand from ZZF's zip and `player-files`: the installer also adjusts the Accel Axe, and without that step yours would work differently from everyone else's.

### 2. Find the `mods` folder

It depends on where your app keeps the game. These are examples; yours may have another name:

| Where the game is | Where ZZF goes |
|---|---|
| A folder of your own | `Internal storage/MHGU/mods/MHGU-ZZF` |
| A folder on the SD card | `SD card/MHGU/mods/MHGU-ZZF` |
| The app's own folder | `Internal storage/Android/data/<app name>/files/mods/MHGU-ZZF` |

In a folder of your own, `mods` sits beside `exefs` and `romfs`. If it is not there, create it, in lower case. Done right, it looks like this:

```text
MHGU/
├─ exefs/
├─ romfs/                  the game: never copy ZZF here
└─ mods/
   └─ MHGU-ZZF/
      ├─ version.txt
      └─ romfs/
         └─ nativeNX/
```

On recent Android versions, the phone's file manager cannot open `Android/data`. Connect the phone to a PC with a USB cable and choose *File transfer*, or use the app's own button to import a mod, if it has one.

### 3. Install

1. Close the game completely and copy your save folder somewhere safe, whole. It is the one called `save_0`, or the one that holds the `system` file; the app's guide says where it is.
2. Do you have Definitive Edition or 403JT's Magnet Spike + Tonfa? They never run together with ZZF. With them still in place, equip a weapon and armour of the base game, delete the equipment sets that use their gear, sell their weapons and save. Then take them out of `mods`.
3. Copy `MHGU-ZZF` into `mods` and wait until the copy ends.
4. If `mods` has a `load_order.txt`, it needs a line that says `MHGU-ZZF`. If your app has a page for mods, check that ZZF is on there.
5. Open the game. If the title screen shows ZZF's logo, it works.

### Update on Android

1. Read the release notes and get the whole new `MHGU-ZZF` folder, as in step 1.
2. Close the game completely and copy your save folder somewhere safe, whole.
3. Delete the old `MHGU-ZZF` from `mods` and copy the new one in its place. Replacing the files works too, but it leaves behind what the new version removed.
4. Open the game.

> [!WARNING]
> - **Do not open the game between deleting the old folder and copying the new one:** without ZZF, a hunter who wears its gear makes the game crash or does not load.
> - **Do not keep the old copy inside `mods`,** not even with another name: the game could load both.
> - **ZZF's gear is in the `mhgu-sdk-*` files of the save folder,** beside `system` and `system_backup`. An app's button to export or import a save may leave them out: copy the whole folder.

Some Android apps do not bring the game's free DLC; their guide says how to add it. If something fails, ask for help with the app's `log.txt`, and say which app and phone you use.

## Use another save

MHGU keeps its save in `save_0`, by default in `%APPDATA%\MHGURecomp\save\save_0` (paste that path into Explorer's address bar). To use another one:

1. Close the game and copy the whole `save_0` folder somewhere safe. Recomp's own backups keep only `system` and `system_backup`, not ZZF's files.
2. Put the two files of the other save, `system` and `system_backup`, in `save_0`. Both must come from the same save, of MHGU 1.4.0 for Switch or Recomp.
3. Move every `mhgu-sdk-*` file out of `save_0`: they belong to the save you replaced. If the other save was played with ZZF, put its own `mhgu-sdk-*` files there.

## Something went wrong?

See [SUPPORT.md](SUPPORT.md). Include your `log.txt` when you report a problem.
