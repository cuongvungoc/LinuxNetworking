#!/usr/bin/env python3
"""Check generated teaching artifacts and internal/source consistency, without sudo."""
from pathlib import Path
import json
import re
import zipfile

ROOT=Path(__file__).resolve().parents[1]
text=(ROOT/'index.html').read_text()
match=re.search(r'<script id="course-data" type="application/json">(.*?)</script>',text,re.S)
assert match,'Missing embedded course data'
data=json.loads(match.group(1))
assert len(data['weeks'])==24
assert [w['n'] for w in data['weeks']]==list(range(1,25))
assert len(data['phases'])==8
assert len(data['glossary'])>=50
assert sum(len(w['tasks'])+1 for w in data['weeks'])==96
combined=(ROOT/'linux-networking-roadmap.md').read_text()
for w in data['weeks']:
    n=w['n']
    assert len(w['sections'])>=5
    assert any(s['solution'] for s in w['sections'])
    assert sum(len(s['text'].split()) for s in w['sections'])>300
    assert f'<a id="week-{n}"></a>' in combined
    for section in w['sections']:
        assert '{{include:' not in section['html']
        for target in re.findall(r'href="(#week-[^"]+)"',section['html']):
            assert re.fullmatch(r'#week-(?:[1-9]|1[0-9]|2[0-4])',target),target
        for file in re.findall(r'data-file="([^"]+)"',section['html']):
            assert file in data['files'],file
for file,source in data['files'].items():
    assert (ROOT/file).read_text()==source,file
with zipfile.ZipFile(ROOT/'linux-networking-labs.zip') as archive:
    assert archive.testzip() is None
    assert set(archive.namelist())==set(data['files'])
    for file,source in data['files'].items():
        assert archive.read(file).decode()==source,file
assert not re.search(r'<(?:script|link)[^>]+(?:src|href)="https?://',text), 'External runtime dependency'
assert '{{include:' not in combined
assert '__COURSE_DATA__' not in text
print(f'PASS: 24 chapters, {data["stats"]["sections"]} sections, {len(data["glossary"])} terms, 96 checkpoints.')
print(f'PASS: {len(data["files"])} embedded lab files match disk and ZIP; internal links/includes valid; no external runtime dependencies.')
