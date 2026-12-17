# Asset format preview

All multi-byte integers are little-endian. The 16-byte outer header contains
four bytes of magic, uint32 version (2), uint32 payload length, uint32 IEEE
CRC32 of the payload. Strict NPAK archives must be at most 256 KiB including
header. Readers reject unknown versions, trailing payload, and incorrect CRC.

## NPAK archive payload

First uint32 count (1-48), followed by count entries of exactly 44 bytes:
32-byte NUL-terminated, zero-padded ASCII filename; uint32 payload-relative
offset; uint32 length; uint32 IEEE CRC32 of entry bytes. Filenames use
[A-Za-z0-9_.-], 1-31 characters, excluding "." and "..". This toolkit emits
strictly sorted unique names, contiguous nonoverlapping data and no trailing
bytes. An entry may be empty. This is a strict subset of the project's
internal format, not a promise of compatibility with every historic pack.

## NTIL payload

uint16 tile width, height and count; two reserved zero bytes; row-major
RGB565 pixels for each tile (uint16 each). Width/height 1-32, count 1-512;
total container <= 256 KiB.

## NMAP payload

uint16 width, uint16 height, uint8 layer count, uint8 collision-present flag,
two reserved zero bytes. Each layer consists of width*height uint16 tile IDs.
If present, collision consists of one byte per cell (0 or 1). Dimensions 1-64,
layers 1-4. Python generates these formats; the C reader validates the archive
envelope and exposes raw entries, not semantic validation of tilemap contents.
