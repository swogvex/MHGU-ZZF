<div align="center">

# Uninstall

**English** · [Español](UNINSTALL.es.md)

</div>

**You do not have to sell or delete anything.** Your ZZF weapons, armour and materials stay in your save and are back if you install ZZF again.

| | How |
|---|---|
| **Windows** | Close the game and open **`UNINSTALL-ZZF.bat`**, next to `mhgurecomp.exe` |
| **Android** | Close the game. In ZZF's app: **Options and help > Remove ZZF** |

- **ZZF 0.7.0 or older?** It has no uninstaller: [update](INSTALL.md) first, then uninstall.
- **Leave the small `MHGU-ZZF` folder in `mods`.** It holds one file, and with it the game opens a save that has ZZF gear.
- **Do not sell what the box shows as unavailable:** that is your ZZF gear.
- On Windows, what was taken out is in `zzf-backups\<date-time>`. Delete it when you like.

> [!CAUTION]
> Never delete the ZZF folder by hand: with ZZF gear in the save, **the game crashes or the hunter does not load**. Did it happen? Install ZZF again and the hunter is back.

## Take out every trace

To go on without that small folder, or to play [Definitive Edition](https://github.com/Scrimas/MHGU-Definitive-Edition#install) again, you need a save from **before** ZZF:

1. Close the game and remove ZZF as above.
2. Delete `MHGU-ZZF` from `mods` and its line from `mods\load_order.txt`.
3. Put your old `system` and `system_backup` back in the save folder, and move every `mhgu-sdk-*` file out of it. What you did after that copy is lost.

ZZF 0.1.0 added no gear: just delete its `MHGU-DE-ZZF` folder.
