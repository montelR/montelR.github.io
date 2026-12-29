"""Check PDF extraction, page count and links against structured résumé content."""
import json
from pathlib import Path
import subprocess
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'src/data-resume.json').read_text())
pdf=root/'dist/Montel_Rice_Resume.pdf'
info=subprocess.check_output(['pdfinfo',str(pdf)],text=True)
assert 'Pages:           1' in info and 'Encrypted:       no' in info
text=subprocess.check_output(['pdftotext','-layout',str(pdf),'-'],text=True)
for value in [data['name'],data['role'],*([x['title'] for x in data['experience']]),*([x['title'] for x in data['projects']]),'Community College of Baltimore County','2018–2024','2024–Present','38 → 0']:
 assert value in text,value
urls=subprocess.check_output(['pdfinfo','-url',str(pdf)],text=True)
for item in data['projects']:assert item['href'] in urls,item['href']
assert 'https://montelr.github.io/contact/' in urls
print('PASS: one-page extractable PDF, approved role/chronology/project facts and clickable links')
