import struct
import unittest
import zlib
from nano_assets import *

class AssetTests(unittest.TestCase):
    def test_rgb(self):
        self.assertEqual((rgb565(255,0,0),rgb565(0,255,0),rgb565(0,0,255)),(0xf800,0x07e0,0x001f))
    def test_roundtrip(self):
        files={"b.bin":b"abc","a.bin":b""}
        self.assertEqual(read_npak(pack_npak(files)),files)
        self.assertEqual(pack_npak(files),pack_npak(dict(reversed(list(files.items())))))
    def test_names(self):
        for name in ("../bad","a/b","x"*32,".","..",""):
            with self.subTest(name=name),self.assertRaises(ValueError):
                pack_npak({name:b"x"})
    def test_budget(self):
        for data in ({}, {str(i):b"" for i in range(49)}, {"a":bytes(MAX_BYTES)}):
            with self.assertRaises(ValueError):
                pack_npak(data)
    def test_corruption(self):
        blob=pack_npak({"x":b"abc"})
        for damaged in (blob[:-1],blob+b"x",blob[:8]+b"\x00"*8+blob[16:],blob[:-1]+b"z"):
            with self.assertRaises(ValueError):
                read_npak(damaged)
    def test_offset_attack_with_valid_crc(self):
        p=bytearray(pack_npak({"x":b"abc"})[16:])
        struct.pack_into("<I",p,36,0xffffffff)
        with self.assertRaises(ValueError):
            read_npak(wrap_container("NPAK",p))
    def test_duplicate_with_valid_crc(self):
        p=bytearray(pack_npak({"a":b"a","b":b"b"})[16:])
        p[48:80]=p[4:36]
        with self.assertRaises(ValueError):
            read_npak(wrap_container("NPAK",p))
    def test_tiles(self):
        b=pack_tileset(2,1,[[0x1234,0x5678]])
        self.assertEqual(b[:4],b"NTIL")
        self.assertEqual(b[16:],struct.pack("<HHH2xHH",2,1,1,0x1234,0x5678))
        with self.assertRaises(ValueError):
            pack_tileset(2,1,[[0]])
    def test_map(self):
        b=pack_map(2,1,[[300,1]],[0,1])
        self.assertEqual(b[16:],struct.pack("<HHBBHHHBB",2,1,1,1,0,300,1,0,1))
        with self.assertRaises(ValueError):
            pack_map(2,1,[[0,1]],[0,2])

if __name__=="__main__":
    unittest.main()
