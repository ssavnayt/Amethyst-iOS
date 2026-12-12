# Minecraft version metadata (authoritative, runtime not tested)

Retrieved: `2026-12-12T14:00:59.808651+00:00`  
Source: `https://piston-meta.mojang.com/mc/game/version_manifest_v2.json`  
Manifest latest: `{'release': '26.4', 'snapshot': '26.4.1-rc-1'}`  
Versions in manifest: 932

> This is **metadata only**. `Запуск на iPad Air 2 не проверен` for every row.
> Regenerate with: `python3 scripts/check_minecraft_versions.py`

| Minecraft | Manifest | Java (major) | Assets | LWJGL | Runtime on iPad Air 2 |
|---|---|---:|---|---|---|
| 1.16.5 | ok (`release`) | 8 | 1.16 | 3.2.1, 3.2.2 | не проверено |
| 1.18.2 | ok (`release`) | 17 | 1.18 | 3.2.1, 3.2.2 | не проверено |
| 1.19.4 | ok (`release`) | 17 | 3 | 3.3.1 | не проверено |
| 1.20.1 | ok (`release`) | 17 | 5 | 3.3.1 | не проверено |
| 1.20.4 | ok (`release`) | 17 | 12 | 3.3.2 | не проверено |
| 1.21 | ok (`release`) | 21 | 17 | 3.3.3 | не проверено |
| 1.21.1 | ok (`release`) | 21 | 17 | 3.3.3 | не проверено |
| 1.21.4 | ok (`release`) | 21 | 19 | 3.3.3 | не проверено |
| 1.21.5 | ok (`release`) | 21 | 24 | 3.3.3 | не проверено |
| 1.21.8 | ok (`release`) | 21 | 26 | 3.3.3 | не проверено |
| 1.21.11 | ok (`release`) | 21 | 29 | 3.3.3 | не проверено |

## Notes

- `java_major` is taken from `javaVersion.majorVersion` of the version JSON; the launcher selects an installed JRE dynamically in `getSelectedJavaHome()`.
- JRE 8, 17, 21 and 25 iOS/arm64 archives are referenced by the upstream Makefile; their HTTP availability was checked separately (see `docs/AUDIT.md`).
- LWJGL native classifiers in Mojang JSON (linux/windows/macos) are not iOS natives. iOS uses the bundled LWJGL dylibs; do not claim support from metadata alone.
