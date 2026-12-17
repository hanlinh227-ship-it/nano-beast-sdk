"""Portable asset tools for constrained handheld game development (NPAK v2)."""
import argparse
import re
import struct
import zlib
from pathlib import Path

ASSET_VER = 2
MAGICS = {"NSPR": 0x5250534E, "NTIL": 0x4C49544E, "NMAP": 0x50414D4E,
          "NSCR": 0x5243534E, "NPAK": 0x4B41504E}
MAX_BYTES = 256 * 1024
MAX_ENTRIES = 48
NAME = re.compile(r"[A-Za-z0-9_.-]{1,31}", re.ASCII)

def rgb565(r: int, g: int, b: int) -> int:
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | ((b & 0xF8) >> 3)

def wrap_container(magic_key: str, payload: bytes) -> bytes:
    crc = zlib.crc32(payload) & 0xFFFFFFFF
    return struct.pack("<IIII", MAGICS[magic_key], ASSET_VER, len(payload), crc) + payload

def _pack_npak(files: dict[str, bytes]) -> bytes:
    names = sorted(files.keys())
    count = len(names)
    data_off = 4 + count * 44
    table = bytearray(struct.pack("<I", count))
    blobs = bytearray()
    for name in names:
        d = files[name]
        nb = name.encode("utf-8")[:31].ljust(32, b"\x00")
        crc = zlib.crc32(d) & 0xFFFFFFFF
        table += struct.pack("<32sIII", nb, data_off + len(blobs), len(d), crc)
        blobs += d
    return wrap_container("NPAK", bytes(table) + bytes(blobs))

def valid_name(name):
    return isinstance(name,str) and NAME.fullmatch(name) and name not in (".","..")

def pack_npak(files):
    """Create a deterministic, bounded archive of named byte blobs."""
    if not 1 <= len(files) <= MAX_ENTRIES:
        raise ValueError("expected 1 to 48 entries")
    for name, data in files.items():
        if not valid_name(name) or not isinstance(data,bytes):
            raise ValueError("invalid name or entry type")
    if 20 + 44 * len(files) + sum(map(len,files.values())) > MAX_BYTES:
        raise ValueError("archive exceeds 256 KiB")
    return _pack_npak(files)

def read_npak(blob):
    """Validate and return entry bytes; reject malformed or noncanonical packs."""
    if not 20 <= len(blob) <= MAX_BYTES:
        raise ValueError("invalid archive length")
    magic, version, length, crc = struct.unpack_from("<4I",blob)
    payload = memoryview(blob)[16:]
    if (magic,version,length) != (MAGICS["NPAK"],2,len(payload)):
        raise ValueError("bad container header")
    if zlib.crc32(payload) != crc:
        raise ValueError("container CRC mismatch")
    count, = struct.unpack_from("<I",payload)
    end = 4 + count * 44
    if not 1 <= count <= MAX_ENTRIES or end > len(payload):
        raise ValueError("invalid entry table")
    result = {}
    previous = ""
    for i in range(count):
        field, offset, size, entry_crc = struct.unpack_from("<32sIII",payload,4+i*44)
        name_raw,sep,padding = field.partition(b"\x00")
        if not sep or any(padding):
            raise ValueError("invalid name padding")
        name = name_raw.decode("ascii")
        if not valid_name(name) or name <= previous:
            raise ValueError("invalid or duplicate entry name")
        if offset != end or size > len(payload)-end:
            raise ValueError("invalid entry bounds")
        data = bytes(payload[offset:offset+size])
        if zlib.crc32(data) != entry_crc:
            raise ValueError("entry CRC mismatch")
        result[name] = data
        previous = name
        end += size
    if end != len(payload):
        raise ValueError("trailing payload")
    return result

def pack_tileset(width,height,tiles):
    """NTIL v2: row-major RGB565 tiles, 16-bit little-endian."""
    if not 1 <= width <= 32 or not 1 <= height <= 32 or not 1 <= len(tiles) <= 512:
        raise ValueError("invalid tileset dimensions")
    if any(len(tile) != width*height for tile in tiles):
        raise ValueError("invalid tile length")
    if 24 + 2*width*height*len(tiles) > MAX_BYTES:
        raise ValueError("tileset too large")
    body = b"".join(struct.pack(f"<{len(tile)}H",*tile) for tile in tiles)
    return wrap_container("NTIL",struct.pack("<HHH2x",width,height,len(tiles))+body)

def pack_map(width,height,layers,collision=None):
    """NMAP v2: uint16 tile IDs, optional one-byte collision mask per cell."""
    if not 1 <= width <= 64 or not 1 <= height <= 64 or not 1 <= len(layers) <= 4:
        raise ValueError("invalid map dimensions")
    cells = width*height
    if any(len(layer) != cells for layer in layers):
        raise ValueError("invalid layer length")
    if collision is not None and (len(collision) != cells or any(v not in (0,1) for v in collision)):
        raise ValueError("invalid collision mask")
    body = b"".join(struct.pack(f"<{cells}H",*layer) for layer in layers)
    return wrap_container("NMAP",struct.pack("<HHBBH",width,height,len(layers),int(collision is not None),0)+body+bytes(collision or []))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action",required=True)
    p = sub.add_parser("pack",help="pack existing files, using only their basenames")
    p.add_argument("output",type=Path); p.add_argument("inputs",nargs="+",type=Path)
    p = sub.add_parser("inspect",help="validate and list entries")
    p.add_argument("archive",type=Path)
    args = parser.parse_args()
    if args.action == "pack":
        if len({p.name for p in args.inputs}) != len(args.inputs):
            parser.error("duplicate input basename")
        if not 1 <= len(args.inputs) <= MAX_ENTRIES or sum(p.stat().st_size for p in args.inputs)+20+44*len(args.inputs)>MAX_BYTES:
            parser.error("archive exceeds budget")
        if any(p.resolve()==args.output.resolve() for p in args.inputs):
            parser.error("output overlaps input")
        args.output.write_bytes(pack_npak({p.name:p.read_bytes() for p in args.inputs}))
    else:
        if args.archive.stat().st_size > MAX_BYTES:
            parser.error("archive exceeds budget")
        for name,data in read_npak(args.archive.read_bytes()).items():
            print(f"{name}\t{len(data)} bytes")

if __name__ == "__main__":
    main()
