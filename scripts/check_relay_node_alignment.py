"""Verify clickable centers from the built HTML land on the rendered glowing cores.
Requires Pillow; run after npm run build.
"""
from html.parser import HTMLParser
from pathlib import Path
import json
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
class Positions(HTMLParser):
    points=None
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if 'data-relay-constellation' in attrs:
            self.points=json.loads(attrs['data-node-positions'])

def main():
    page=Positions()
    page.feed((ROOT/'dist/projects/indigo-relay/index.html').read_text())
    assert page.points and len(page.points)==13
    count=0
    for i,points in enumerate(page.points):
        assert len(points)==4
        with Image.open(ROOT/'dist/assets/relay-constellation'/f'frame-{i:02}.webp') as im:
            rgb=im.convert('RGB')
            for j,(x,y) in enumerate(points):
                px,py=round(x*rgb.width/100),round(y*rgb.height/100)
                assert 3<=px<rgb.width-3 and 3<=py<rgb.height-3
                crop=rgb.crop((px-3,py-3,px+4,py+4))
                luminance=sum(sum(pixel)/3 for pixel in (crop.get_flattened_data() if hasattr(crop,"get_flattened_data") else crop.getdata()))/49
                assert luminance>145,(i,j,px,py,luminance)
                count+=1
    print(f'PASS: {count} projected centers on luminous Blender node cores')
if __name__=='__main__':main()
