"""Check PDF reading order, page count and links against structured résumé content."""
import json
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
data = json.loads((root / 'src/data-resume.json').read_text())
pdf = root / 'dist/Montel_Rice_Resume.pdf'
info = subprocess.check_output(['pdfinfo', str(pdf)], text=True)
assert 'Pages:           1' in info and 'Encrypted:       no' in info
expected = [
    data['name'], data['role'], 'montelr.github.io | Contact | GitHub',
    'PROFESSIONAL SUMMARY', data['summary'], 'TECHNICAL SKILLS',
    *(f"{item['label']}: {item['text']}" for item in data['skills']),
    'PROFESSIONAL EXPERIENCE',
]
for item in data['experience']:
    expected.append(f"{item['title']} | {item['setting']} | {item['dates']}")
    expected.extend(f'• {detail}' for detail in item['details'])
expected.extend([
    'INDEPENDENT TECHNICAL PROJECTS',
    *(f"{item['title']}: {item['detail']}" for item in data['projects']),
    data['attribution'], 'EDUCATION', data['education'],
])
expected_text = ' '.join(' '.join(expected).split())
for options in ([], ['-layout'], ['-raw']):
    extracted = subprocess.check_output(['pdftotext', *options, str(pdf), '-'], text=True)
    assert ' '.join(extracted.split()) == expected_text, f'Unexpected reading order or text: {options}'
    if options == ['-layout']:
        skill = next(item for item in data['skills'] if item['label'] == 'Development & QA')
        assert f"{skill['label']}: {skill['text']}" in extracted, 'Development & QA must fit on one line'

urls = subprocess.check_output(['pdfinfo', '-url', str(pdf)], text=True)
actual_urls = [line.split()[-1] for line in urls.splitlines()[1:] if line.strip()]
assert actual_urls == [
    'https://montelr.github.io/', 'https://montelr.github.io/contact/',
    'https://github.com/montelR', *(item['href'] for item in data['projects']),
], actual_urls
print('PASS: one searchable page, exact structured text in reading order, and all seven links')
