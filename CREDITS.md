# Credits and asset provenance

## Source code

PokeClock Study Pet source code is released under the [MIT License](LICENSE). It was written for this project and depends on:

- **PySide6** (LGPLv3 / commercial dual licence) — GUI framework, `QMovie` animation, system tray.
- **PyInstaller** (GPLv2 with exception) — Windows single-file packaging.
- **Python 3.10+** — runtime.

## Artwork

- `assets/sprites/*.gif` — Generation V black-white animated Pokémon sprites downloaded from the public [PokeAPI/sprites](https://github.com/PokeAPI/sprites) repository via `download_sprites.py` (37 files, ~1.5 MB). © Nintendo / Game Freak / Creatures Inc. Included for personal, non-commercial study and local use only. They are not distributed with any licence grant from this project.
- Emoji fallback — rendered by the Windows system font "Segoe UI Emoji"; no emoji artwork is bundled.
- Interface previews in `docs/` — screenshots of this application.

## Trademarks

"Pokémon", "Pikachu", "Eevee" and all other creature names are trademarks or copyrighted terms of their respective owners. This project is an independent fan-made learning demo and is not endorsed by, affiliated with, or sponsored by Nintendo, Game Freak, Creatures Inc. or The Pokémon Company.

## Before public or commercial release

1. Replace every GIF in `assets/sprites/` with original character art (sequence frames or GIF); rendering code needs no change.
2. Rename creatures and update `app/creatures.py`, both READMEs, `llms.txt` and in-app text.
3. Obtain written permission from rights holders if you intend to keep any protected names or images.

See [docs/ORIGINAL_SPRITES.md](docs/ORIGINAL_SPRITES.md) for the complete original-sprite guide: technical specs (96×96 transparent looping GIF), the 23-creature / 37-slot mapping table, step-by-step replacement, a verification script, and CC0 / CC BY attribution templates.
