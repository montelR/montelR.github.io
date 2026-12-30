"""Encode the original Blender RGBA renders for the web."""
from pathlib import Path
from PIL import Image
import sys
src=Path(sys.argv[1]); dest=Path(__file__).resolve().parents[1]/'public/assets/underlay-device';dest.mkdir(exist_ok=True)
total=0
for i in range(36):
    f=src/f'frame-{i:02d}.png'
    with Image.open(f) as im:
        assert im.size==(720,820) and im.mode=='RGBA'
        out=dest/f.with_suffix('.webp').name
        im.save(out,'WEBP',quality=80,method=6,alpha_quality=88)
        with Image.open(out) as result: assert result.size==(720,820) and result.mode=='RGBA'
        total+=out.stat().st_size
        print(out.name,out.stat().st_size)
print('TOTAL',total)
assert total<1_300_000
