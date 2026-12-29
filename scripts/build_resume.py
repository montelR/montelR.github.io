"""Build the one-page PDF from the same JSON rendered by resume.astro."""
import json
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab import rl_config
rl_config.invariant = 1
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / 'src/data-resume.json').read_text())
pdfmetrics.registerFont(TTFont('DejaVu', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DejaVu-Bold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='NameCustom',fontName='DejaVu-Bold',fontSize=20,leading=24,textColor=colors.HexColor('#211c29'),spaceAfter=5))
styles.add(ParagraphStyle(name='RoleCustom',fontName='DejaVu-Bold',fontSize=10,leading=13,textColor=colors.HexColor('#6841a0'),spaceAfter=6))
styles.add(ParagraphStyle(name='SectionCustom',fontName='DejaVu-Bold',fontSize=10,leading=13,textColor=colors.HexColor('#6841a0'),spaceBefore=7,spaceAfter=3))
styles.add(ParagraphStyle(name='BodyCustom',fontName='DejaVu',fontSize=8.7,leading=11.6,textColor=colors.HexColor('#211c29'),spaceAfter=3))
styles.add(ParagraphStyle(name='SmallCustom',fontName='DejaVu',fontSize=8.3,leading=11.2,textColor=colors.HexColor('#514d5b'),spaceAfter=2))
S=[]
def para(text,style='BodyCustom'):
    S.append(Paragraph(text,styles[style]))
def section(text): para(escape(text),'SectionCustom')
para(escape(data['name']),'NameCustom');para(escape(data['role']),'RoleCustom')
para('<link href="https://montelr.github.io/" color="#6841a0">montelr.github.io</link>  |  <link href="https://montelr.github.io/contact/" color="#6841a0">Contact</link>  |  <link href="https://github.com/montelR" color="#6841a0">GitHub</link>','SmallCustom')
section('PROFESSIONAL SUMMARY');para(escape(data['summary']))
section('TECHNICAL SKILLS')
for item in data['skills']:para('<b>'+escape(item['label'])+':</b> '+escape(item['text']))
section('PROFESSIONAL EXPERIENCE')
for item in data['experience']:
    para('<b>'+escape(item['title'])+'</b> | '+escape(item['setting'])+' | '+escape(item['dates']))
    for detail in item['details']:para('• '+escape(detail),'SmallCustom')
section('INDEPENDENT TECHNICAL PROJECTS')
for item in data['projects']:
    para('<link href="'+item['href']+'" color="#6841a0"><b>'+escape(item['title'])+'</b></link>: '+escape(item['detail']),'SmallCustom')
para(escape(data['attribution']),'SmallCustom')
section('EDUCATION');para(escape(data['education']),'SmallCustom')
out=ROOT/'public/Montel_Rice_Resume.pdf'
SimpleDocTemplate(str(out),pagesize=letter,rightMargin=42,leftMargin=42,topMargin=35,bottomMargin=35,title='Montel Rice - Resume',author='Montel Rice').build(S)
print(out)
