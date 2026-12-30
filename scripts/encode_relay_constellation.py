"""Encode the original Indigo Relay holographic map frames for the web."""
import sys
from pathlib import Path
from PIL import Image
src=Path(sys.argv[1]);dest=Path(__file__).resolve().parents[1]/'public/assets/relay-constellation';dest.mkdir(exist_ok=True)
total=0
for i in range(13):
    with Image.open(src/f'frame-{i:02d}.png') as im:
        assert im.size==(900,760)
        out=dest/f'frame-{i:02d}.webp'
        im.convert('RGB').save(out,'WEBP',quality=82,method=6)
        with Image.open(out) as check:assert check.size==(900,760)
        total+=out.stat().st_size;print(out.name,out.stat().st_size)
print('TOTAL',total);assert total<1_300_000
