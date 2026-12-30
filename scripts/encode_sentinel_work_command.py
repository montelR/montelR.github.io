"""Encode the original command-deck renders as web-optimized still views."""
from pathlib import Path
import argparse,hashlib
from PIL import Image
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('--output',type=Path,default=Path('public/assets/sentinel-work-command'));a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=True)
 seen=set();total=0
 for i in range(19):
  source=a.input/f'frame-{i:02}.png';dest=a.output/f'frame-{i:02}.webp'
  with Image.open(source) as im:
   assert im.size==(960,608),source
   im.convert('RGB').save(dest,format='WEBP',quality=84,method=6)
  data=dest.read_bytes();digest=hashlib.sha256(data).hexdigest()
  assert digest not in seen,dest
  seen.add(digest);total+=len(data)
 print(f'19 distinct WebP frames; {total:,} bytes total; poster {(a.output/"frame-12.webp").stat().st_size:,} bytes')
if __name__=='__main__':main()
