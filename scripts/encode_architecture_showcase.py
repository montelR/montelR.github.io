"""Convert the current Sentinel Work RGBA architecture renders into compressed WebP frames."""
import sys
from pathlib import Path
from PIL import Image
source=Path(sys.argv[1]);root=Path(__file__).resolve().parents[1]/'public/assets/architecture'
for name in ('sentinel-work',):
    dest=root/name;dest.mkdir(parents=True,exist_ok=True);total=0
    for i in range(9):
        with Image.open(source/name/f'frame-{i:02d}.png') as im:
            assert im.size==(760,830) and im.mode=='RGBA'
            path=dest/f'frame-{i:02d}.webp';im.save(path,'WEBP',quality=83,method=6,alpha_quality=90)
            total+=path.stat().st_size
            with Image.open(path) as check:assert check.size==(760,830) and check.mode=='RGBA'
            print(name,path.name,path.stat().st_size)
    print(name,'TOTAL',total)
    assert total<800_000
