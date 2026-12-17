"""Generate original synthetic test data, not game assets."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from nano_assets import pack_npak
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=True)
blob=pack_npak({"fixture.bin":b"abc","empty.bin":b""})
(out/"valid.npak").write_bytes(blob)
(out/"invalid.npak").write_bytes(blob[:-1]+bytes([blob[-1]^1]))
