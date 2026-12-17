import json,re,sys,pathlib
W=pathlib.Path(__file__).parent; S=W.parent/'slides'/'project'
deck=json.loads((S/'deck.json').read_text())
css=(S/'deck.css').read_text()
BLOB={'0d37db7300e9eb431257dbb96bdc75bc':'9cb58d08c10a81d0544be5e99ce78c7e','5ad33a1d7ac29a4d744fbf084af69862':'528462f6ea1949aa7309c7820e78d80b'}
order=list(deck['order'])
starts={v['start']:k for k,v in deck['sections'].items()}
frames=[]
for sid in order:
    h=(S/'slides'/f'{sid}.html').read_text().strip()
    for a,b in BLOB.items(): h=h.replace(a,b)
    if sid=='results':
        h=re.sub(r'<p class="lead">.*?</p>','<p class="lead" id="resLead">Đang tải kết quả…</p>',h,flags=re.S)
        h=h.replace('</section>','''<div class="resgrid"><div class="resbody" id="resBody" tabindex="0" aria-label="Kết quả theo từng câu hỏi"></div>
<aside class="resside"><p class="minit">Định vị bộ quà VTC theo ý kiến</p><div class="mini" data-mini></div>
<div class="mini-l"><span><i class="me"></i>Anh chị</span><span><i class="ot"></i>Thành viên khác</span><span><i class="av"></i>Trung bình</span></div>
<p style="margin-top:28px"><button class="btn" id="copyBtn" type="button">Sao chép bản tổng hợp</button></p><p class="status" id="copyState" hidden></p></aside></div>
</section>''')
    frames.append(h)
    if sid=='results':
        frames.append('''<section id="history" class="dark">
<p class="eyebrow">Phần IV. Tổng hợp</p>
<h2>Lưu và xem lại từng phiên bản trả lời</h2>
<div class="hgrid"><div>
<div class="snapbox"><p class="minit">Chốt câu trả lời hiện tại của anh chị thành một phiên bản</p>
<div class="snaprow"><input id="snapLabel" type="text" maxlength="80" placeholder="Tên phiên bản, ví dụ: sau buổi họp 18/12" aria-label="Tên phiên bản"><button class="btn" id="snapBtn" type="button">Lưu phiên bản</button></div>
<p class="status" id="snapState" hidden></p></div>
<div class="people" id="people"></div></div>
<div class="verview" id="verView" tabindex="0" aria-label="Nội dung phiên bản"></div></div>
</section>''')
app=(W/'app.js').read_text()
shell=(W/'shell.html').read_text()
fonts=''.join(f'<link rel="stylesheet" href="{f["href"]}">' for f in deck['faces'].values())
body=''.join(f'<div class="frame" aria-roledescription="slide">{h}</div>\n' for h in frames)
out=shell.replace('/*DECKCSS*/',css).replace('<!--FONTS-->',fonts).replace('<!--SLIDES-->',body).replace('/*APP*/',app)
(W.parent/'index.html').write_text(out)
print(len(frames),'slides',len(out),'bytes')
