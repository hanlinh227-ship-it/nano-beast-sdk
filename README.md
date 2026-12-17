# Nano Beast SDK - asset tools (early preview)

A small open-source Python and portable C99 toolkit for resource-constrained
handheld game projects, extracted from the NANO BEAST development pipeline
and adapted into a standalone package. NPAK v2 supports deterministic,
bounded asset archives with CRC32 integrity checks. The Python tools also
generate RGB565 NTIL tilesets and NMAP tilemaps with optional collision data.
The C99 archive reader uses caller-owned memory and allocates no heap.

**Scope:** this is an early asset-toolkit preview, not a complete game engine
or device SDK. It contains no Apple firmware, proprietary game assets,
device deployment tools, or third-party SDK binaries. NANO BEAST is an
independent original game project targeting iPod nano (7th generation);
native deployment and device performance have not been validated.
This repository is independent of Apple.

## Quick start

Python 3.10+ (standard library only). Use any C99 compiler for the reader.

    python -m unittest -v
    python tests/generate_fixtures.py build
    python nano_assets.py inspect build/valid.npak
    cc -std=c99 -Wall -Wextra -Werror -Iinclude src/nb_pack.c tests/check_pack.c -o build/check_pack
    ./build/check_pack build/valid.npak good
    ./build/check_pack build/invalid.npak bad

To package your own files:

    python nano_assets.py pack build/example.npak path/to/sprite.bin path/to/map.bin
    python nano_assets.py inspect build/example.npak

Input files are stored using their basenames. See [format details](FORMAT.md).
CRC32 detects accidental corruption; it is not a signature or authentication.
Only use archives from trusted sources and validate decoded asset contents
before rendering or loading them. No paid services are required.

## Roadmap

- Extend standalone format documentation and cross-language golden vectors.
- Add sprite and audio tooling with synthetic fixtures.
- Benchmark CPU, memory and I/O on supported handhelds when testing is possible.

Issues, reproducible test cases and patches are welcome. No claim is made
about current external adoption or community size. Licensed under MIT.
