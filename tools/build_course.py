#!/usr/bin/env python3
"""Build the standalone HTML and complete Markdown textbook from editable sources."""
from pathlib import Path
import html
import json
import re
import base64
import io
import zipfile
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT / 'course'

def fence(tokens, index, options, env):
    token = tokens[index]
    info = token.info.strip().split()
    language = info[0] if info else 'text'
    file = next((x[5:] for x in info if x.startswith('file=')), None)
    label = file or language.upper()
    button = f'<button class="copy-btn" data-file="{html.escape(file, quote=True)}">Tải file ↓</button>' if file else ''
    return ('<div class="code-wrap"><div class="code-head"><span>'+html.escape(label)+
            '</span><span class="code-buttons">'+button+
            '<button class="copy-btn" data-copy-inline>Sao chép</button></span></div>'+
            '<pre><code>'+html.escape(token.content)+'</code></pre></div>\n')

md = MarkdownIt('commonmark', {'html': False}).enable('table')
md.renderer.rules['fence'] = fence
files = {}
for file in sorted((ROOT/'labs').iterdir()):
    if file.is_file() and (file.suffix in {'.c','.h','.py','.sh','.nft','.md'} or file.name == 'Makefile'):
        files[file.relative_to(ROOT).as_posix()] = file.read_text()

def expand(text, for_html=False):
    def include(match):
        name = match.group(1)
        if name not in files:
            raise ValueError('Missing source include: '+name)
        suffix=Path(name).suffix
        lang={'.c':'c','.h':'c','.sh':'bash','.py':'python','.nft':'nft'}.get(suffix,'makefile')
        src=files[name].rstrip()
        if for_html:
            return f'```{lang} file={name}\n{src}\n```'
        return f'**Tệp: `{name}`**\n\n```{lang}\n{src}\n```'
    return re.sub(r'\{\{include:([^}]+)\}\}', include, text)

def build():
    data=json.loads((COURSE/'roadmap.json').read_text())
    data['files']=files
    archive=io.BytesIO()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for name,content in files.items():
            info=zipfile.ZipInfo(name, date_time=(2026,12,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=(0o755 if name.endswith('.sh') else 0o644)<<16
            z.writestr(info,content)
    archive_bytes=archive.getvalue()
    (ROOT/'linux-networking-labs.zip').write_bytes(archive_bytes)
    data['archive']={'name':'linux-networking-labs.zip','base64':base64.b64encode(archive_bytes).decode()}
    glossary=json.loads((COURSE/'glossary.json').read_text())
    data['glossary']=glossary
    sections_total=0
    toc=[]
    chapters=[]
    # Superseded short lesson bodies are not shipped to readers or searched.
    for w in data['weeks']:
        n=w['n']; raw=(COURSE/'chapters'/f'{n:02d}.md').read_text()
        split=re.split(r'^## (.+)\n',raw,flags=re.M)
        assert not split[0].strip(),f'Chapter {n} must begin with a level-2 heading'
        sections=[]
        for i in range(1,len(split),2):
            heading,body=split[i],split[i+1].strip()
            content=expand(body,True)
            # Search prose and source code, independently of the HTML representation.
            plain=re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',expand(body))
            sections.append({'id':f's-{len(sections)}','title':heading,'html':md.render(content),
                             'text':plain,'solution':heading.startswith('Lời giải')})
        assert len(sections)>=5,f'Chapter {n} lacks substantive sections'
        assert any(s['solution'] for s in sections),f'Chapter {n} lacks worked solutions'
        w['sections']=sections
        w['searchText']=' '.join(s['title']+' '+s['text'] for s in sections)
        w['artifact']=f'notes/week-{n:02d}.md, kết quả bài tập và bằng chứng của chương; mã mẫu nằm trong labs/.'
        for key in ('theory','steps','code','expected','fault'):
            w.pop(key,None)
        sections_total+=len(sections)
        toc.append(f'- [Chương {n:02d} — {w["title"]}](#week-{n})')
        expanded=expand(raw)
        expanded=re.sub(r'^## ', '### ',expanded,flags=re.M)
        chapters.append(f'<a id="week-{n}"></a>\n\n## Chương {n:02d} — {w["title"]}\n\n'+expanded)
    # Tasks now evaluate learning and supplied examples, rather than asking readers to find missing material.
    for w in data['weeks']:
        w['tasks']=[
            'Đọc các mục và tự giải thích được cơ chế của chương.',
            'Chạy lab/mã mẫu hoặc phân tích mô hình minh họa; ghi rõ phần chưa thực hành.',
            'Làm bài tập trước khi mở lời giải và ghi lại điều đã sửa trong cách hiểu.'
        ]
    extra=[
        ('socket','Linux man-pages · Socket API','https://man7.org/linux/man-pages/man7/socket.7.html','Userspace'),
        ('epoll','Linux man-pages · epoll','https://man7.org/linux/man-pages/man7/epoll.7.html','Userspace'),
        ('rfc-tcp','RFC 9293 · TCP','https://www.rfc-editor.org/rfc/rfc9293.html','Giao thức'),
        ('rfc-ipv6','RFC 8200 · IPv6','https://www.rfc-editor.org/rfc/rfc8200.html','Giao thức'),
        ('rfc-dhcp','RFC 2131 · DHCPv4','https://www.rfc-editor.org/rfc/rfc2131.html','Giao thức'),
        ('rfc-dns','RFC 1035 · DNS','https://www.rfc-editor.org/rfc/rfc1035.html','Giao thức'),
        ('skb','Linux kernel · sk_buff','https://docs.kernel.org/networking/skbuff.html','Kernel'),
        ('dma','Linux kernel · DMA API','https://docs.kernel.org/core-api/dma-api-howto.html','Phần cứng'),
        ('scaling','Linux kernel · Networking scaling','https://docs.kernel.org/networking/scaling.html','Hiệu năng'),
        ('phylink','Linux kernel · phylink','https://kernel.org/doc/html/latest/networking/sfp-phylink.html','Phần cứng'),
        ('dsa','Linux kernel · DSA','https://docs.kernel.org/networking/dsa/dsa.html','Phần cứng'),
    ]
    for ident,title,url,kind in extra:
        data['resources'].append(dict(id=ident,title=title,url=url,kind=kind,note='Nguồn kiểm chứng và đọc sâu thêm. Kiến thức cần cho phạm vi khóa học đã được diễn giải trong các chương.'))
    data['resources'][0]['note']='Slides và lab bổ sung. Giáo trình này chứa phần học chính, không yêu cầu đọc khóa học ngoài để hoàn thành.'
    data['stats']={'chapters':24,'sections':sections_total,'files':len(files)}
    header='''# Giáo trình tự học Linux Networking cho Embedded Software Engineer

> 24 chương / 24 tuần · 8–10 giờ/tuần · biên soạn 01/12/2026.

## Cách sử dụng giáo trình

Đọc lần lượt từ nền tảng tới ứng dụng, kernel, phần cứng và hiệu năng. Mỗi chương có giảng giải, ví dụ, lab, bài tập và lời giải. Nội dung cần học nằm trong tài liệu; liên kết ngoài dùng để kiểm chứng hoặc đọc sâu thêm. Các khối mã dài là source hoàn chỉnh được cung cấp cùng tài liệu.

Giả định biết C cơ bản và terminal; chương 1 ôn các phần C đặc biệt quan trọng cho networking. Máy học cần Linux/VM, compiler và các gói được liệt kê trong chương 1. Lần cài gói ban đầu cần repository hoặc bộ cài offline; việc đọc và lab nội bộ không cần Internet. Phần board có mô hình đủ để phân tích khi chưa có phần cứng, nhưng chỉ đánh dấu đã thực hành board sau khi đo thật.

Một nhịp học: đọc và dự đoán → chạy ví dụ → tạo lỗi → ghi bằng chứng → làm bài tập → đối chiếu lời giải. Output minh họa được ghi rõ; số đo thực phụ thuộc kernel, phần cứng và tải. Không giả định tài liệu đã kiểm chứng mọi board/BSP.

Mở `index.html` để dùng mục lục nhỏ, tìm kiếm, đánh dấu tiến độ, ghi chú, tải mã mẫu và tiếp tục vị trí đọc. Trang hoạt động offline và không tải thư viện ngoài. Dữ liệu học lưu trên trình duyệt; dùng Sao lưu JSON để chuyển máy/đường dẫn. Mã nguồn, capture và report của bạn cần sao lưu riêng.

## Mục lục

'''+ '\n'.join(toc)+'\n\n'
    summary='## Khung 8 giai đoạn\n\n| Tuần | Nội dung |\n|---|---|\n'+'\n'.join(f'| {p["range"]} | {p["title"]} |' for p in data['phases'])+'\n\n'
    terms='\n\n<a id="glossary"></a>\n\n## Thuật ngữ tra nhanh\n\n'+'\n\n'.join(f'**{t["term"]}** — {t["definition"]} [Học ở chương {t["week"]}](#week-{t["week"]}).' for t in glossary)
    refs='\n\n## Nguồn kiểm chứng và đọc thêm (không bắt buộc)\n\n'+'\n'.join(f'- [{r["title"]}]({r["url"]})' for r in data['resources'])+'\n'
    (ROOT/'linux-networking-roadmap.md').write_text(header+summary+'\n\n'.join(chapters)+terms+refs)
    payload=json.dumps(data,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    template=(COURSE/'template.html').read_text()
    assert template.count('__COURSE_DATA__')==1
    (ROOT/'index.html').write_text(template.replace('__COURSE_DATA__',payload))
    print(f'Built 24 chapters / {sections_total} sections / {len(files)} downloadable lab files.')

if __name__=='__main__':
    build()
