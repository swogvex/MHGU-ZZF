# Security policy

## Supported versions

| Version | Supported |
|---|:-:|
| Latest release | ✅ |
| Older releases | ❌ Update first |

## What ZZF touches

| Part | What it does | Risk we guard against |
|---|---|---|
| Forge plugin (C17) | Runs inside the game through MHGU Recomp | Crashes, memory errors, broken saves |
| Installer and updater (PowerShell) | Put ZZF in Recomp's `mods` folder and keep a backup of what they replace | A damaged or swapped download, a half-done install |
| Converters (Python and Rust) | Read your own files and write game archives on your PC | Files that are damaged or crafted to attack the tool |
| Android app (Java) | Installs, updates and removes ZZF, and exports or imports your save | A damaged or swapped pack, a half-done install, a lost save |
| Save file | Keeps what ZZF adds in its own file | Loss of progress |

ZZF's programs never ask for passwords, keys or accounts, and use no online service of ZZF's own. The Windows ones never download game files. The player files page linked in the guides is a separate website with its own password: never type there one that you use anywhere else. The installer downloads nothing. `UPDATE-ZZF.bat` runs only when you open it: it asks GitHub for ZZF's latest release, downloads that zip over HTTPS and installs it only if its SHA-256 matches the one GitHub publishes. It sends nothing about you. On Android, `ZZF.apk` needs the permission to manage files, to reach the game's `mods` and save folders. It downloads only from the link you paste, checks the whole pack before it changes anything, and copies your save before it replaces one. Online play goes through MHGU Recomp.

## Report a vulnerability

Please **do not** open a public issue. Use GitHub's [private vulnerability report](https://github.com/swogvex/MHGU-ZZF/security/advisories/new) and include:

1. What is affected (plugin, a converter, the save) and the ZZF version.
2. The steps that show the problem.
3. What an attacker could do with it.

You will get an answer within 7 days. Fixes ship in a new release, and reporters are credited unless they prefer not to be.

## Our own safeguards

- CI refuses game data and scans for leaked secrets on every push.
- GitHub Actions are pinned to exact commits and run with read-only permissions.
- Converters check sizes, offsets and paths before trusting a file, and never write outside their output folder.
- Saves are backed up before any tool touches them.
