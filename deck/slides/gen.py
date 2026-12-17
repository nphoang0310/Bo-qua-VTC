import json, re, os, html
D = json.load(open('/tmp/claude-0/s/613371142504/scratchpad/sl/dump.json'))
ROOT = '/tmp/claude-0/s/613371142504/scratchpad/sl/deck'
os.makedirs(ROOT + '/project/slides', exist_ok=True)
E = html.escape

def icon(name, size=56, color='#C9A45C', label='biểu tượng'):
    s = D['icons'][name]
    s = re.sub(r'<svg[^>]*>', f'<svg viewBox="0 0 24 24" aria-label="{label}" style="width:{size}px;height:{size}px" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">', s, 1)
    return s

def ill(slot, w, h):
    s = D['figs'][slot]
    m = re.search(r'aria-label="([^"]*)"', s)
    lab = (m.group(1) if m else 'Hình minh hoạ').replace(' (hình minh hoạ)', '')
    vb = re.search(r'viewBox="([^"]*)"', s).group(1)
    s = re.sub(r'<svg[^>]*>', f'<svg viewBox="{vb}" aria-label="{E(lab)} (minh hoạ, có thể thay bằng ảnh thật)" style="width:{w}px;height:{h}px;display:block">', s, 1)
    assert '<text' not in s
    return s

def head(eyebrow, title, lead=None):
    o = f'<p class="eyebrow">{eyebrow}</p>\n<h2>{title}</h2>\n'
    if lead: o += f'<p class="lead">{lead}</p>\n'
    return o

SL = {}
def slide(id, cls, body):
    SL[id] = f'<section id="{id}" class="{cls}">\n{body}</section>\n'

# ---------- content slides ----------
cov = D['cover']
cov = re.sub(r'<svg[^>]*>', '<svg viewBox="0 0 420 400" aria-label="Hộp quà sơn mài đỏ với nơ vàng" style="position:absolute;right:128px;top:250px;width:620px;height:590px">', cov, 1)
slide('cover', 'deep', f'''<div class="cover-col">
<p class="eyebrow">Tài liệu thảo luận nội bộ, tháng 12/2026</p>
<h1>Bộ quà VTC</h1>
<p class="h1sub">Khảo sát &amp; Định hướng</p>
<p class="lead">Cùng nhìn thị trường quà tặng doanh nghiệp, các xu hướng đang định hình nó, rồi lắng nghe định hướng của ban lãnh đạo cho bộ quà VTC.</p>
</div>
{cov}
''')

ag = [('I','Lý thuyết bộ quà','Vai trò, cấu trúc, phân cấp, kèm câu hỏi'),('II','Thị trường','Nhóm sản phẩm, kiểu hộp, phong cách, Nhật – Trung – Hàn, kèm câu hỏi'),('III','Xu hướng','Màu, thiết kế, vật phẩm, bền vững, cá nhân hoá, kèm câu hỏi'),('IV','Tổng hợp ý kiến','Kết quả khảo sát và bước tiếp theo')]
slide('agenda', 'dark', '<p class="eyebrow">Lộ trình buổi thảo luận</p>\n<div class="grid2 agenda">\n' + ''.join(f'<div class="ag"><p class="roman">{n}</p><div><p class="t44">{t}</p><p class="dim">{d}</p></div></div>\n' for n,t,d in ag) + '</div>\n')

st = [('1','Slide nội dung','Điều cần hiểu về lý thuyết, thị trường, xu hướng'),('2','Slide câu hỏi','Câu hỏi gợi mở dựa trên đúng nội dung vừa xem'),('3','Tổng hợp','Ý kiến tự lưu, được tổng hợp ở cuối buổi')]
def steps(items):
    return '<div class="steps">\n' + ''.join(f'<div class="step"><p class="stepn">{n}</p><h3>{t}</h3><p class="dim">{d}</p></div>\n' for n,t,d in items) + '</div>\n'
slide('survey-start', 'deep', head('Cách tham gia khảo sát','Xem đến đâu, góp ý đến đó') + steps(st) + '<p class="note">Ý kiến được lưu kèm tên tài khoản. Mọi người mở deck đều xem được phần tổng hợp.</p>\n')

five = [('people','Tặng ai','Người nhận'),('cal','Dịp nào','Thời điểm, thời hạn'),('chat','Nói gì','Câu chuyện'),('palette','Trông thế nào','Concept'),('coin','Bao nhiêu','Số lượng, ngân sách')]
slide('t-five', 'dark', head('Phần I. Lý thuyết bộ quà','Năm câu hỏi mọi bộ quà phải trả lời','Đây cũng là khung của phần khảo sát cuối buổi.') +
 '<div class="row5">\n' + ''.join(f'<div class="q5"><div class="ring">{icon(i,56)}</div><p class="t44">{t}</p><p class="dim">{d}</p></div>\n' for i,t,d in five) + '</div>\n')

fac = [('01','Mức độ phù hợp với người nhận','Đúng nhu cầu, vai trò, văn hoá của người nhận',0),('02','Câu chuyện và ý nghĩa','Thông điệp rõ, gắn với doanh nghiệp và dịp tặng',56),('03','Chất lượng và giá trị sử dụng','Bền, an toàn, dùng được lâu',84),('04','Tính thẩm mỹ và trải nghiệm','Đẹp khi nhìn, có cảm xúc khi mở',56),('05','Mức độ thể hiện thương hiệu','Hiện diện vừa đủ, không lấn át món quà',0)]
slide('t-factors', 'dark', '<div class="split">\n<div class="splitl">' + head('Phần I. Lý thuyết bộ quà','Năm yếu tố cần cân nhắc khi sản xuất một bộ quà','Đây là thước đo để đánh giá mọi phương án concept sau này.') + '</div>\n<div class="arc">\n' +
 ''.join(f'<div class="fac" style="margin-left:{o}px"><p class="facn">{n}</p><div><h3>{t}</h3><p class="dim">{d}</p></div></div>\n' for n,t,d,o in fac) + '</div>\n</div>\n')

roles = [('heart','Gắn kết quan hệ','Lời cảm ơn có hình hài, đến đúng dịp có ý nghĩa với người nhận.'),('eye','Hiện diện thương hiệu','Món đồ dùng được nhắc tên doanh nghiệp suốt nhiều tháng.'),('book','Tuyên ngôn văn hoá','Chất liệu, màu sắc, lời nhắn nói thay doanh nghiệp là ai.')]
slide('t-roles', 'light', head('Phần I. Lý thuyết bộ quà','Quà doanh nghiệp làm ba việc cùng lúc') + '<div class="cards3">\n' +
 ''.join(f'<div class="card">{icon(i,64,"#A8322A")}<p class="t44">{t}</p><p class="dim">{d}</p></div>\n' for i,t,d in roles) + '</div>\n')

lay = [('#4A1D18','Bao bì','Kiểu hộp, chất liệu, cách mở. Ấn tượng ba giây đầu.'),('#7E2A23','Vật phẩm','Chọn theo người nhận, dịp tặng, ngân sách.'),('#A8322A','Câu chuyện','Thiệp, lời chúc, mã QR. Biến món đồ thành món quà.')]
slide('t-layers', 'dark', '<div class="split">\n<div class="splitl">' + head('Phần I. Lý thuyết bộ quà','Ba lớp của một bộ quà','Chạm lớp ngoài trước, nhớ lâu nhất lớp trong cùng.') +
 '<div class="legend">\n' + ''.join(f'<div class="lg"><div class="sq" style="background:{c}"></div><div><h3>{t}</h3><p class="dim">{d}</p></div></div>\n' for c,t,d in lay) + '</div>\n</div>\n'
 '<div class="nest1"><p class="nestl">Bao bì</p><div class="nest2"><p class="nestl">Vật phẩm</p><div class="nest3"><p class="t44">Câu chuyện</p></div></div></div>\n</div>\n')

tiers = [('Đặc biệt',42,'#5A231D','Lãnh đạo cơ quan quản lý, đối tác chiến lược','Hộp thủ công, gỗ, sơn mài, đánh số riêng'),('Cao cấp',60,'#7E2A23','Khách hàng lớn, đối tác thân thiết','Hộp cứng giấy mỹ thuật, ép kim, nam châm'),('Tiêu chuẩn',78,'#A8322A','Khách hàng, đối tác rộng','Hộp cứng hoặc hộp gấp in nhận diện'),('Nội bộ',96,'#B9665A','Cán bộ nhân viên','Túi vải, hộp gấp dùng lại, có thể tự chọn quà')]
slide('t-tiers', 'light', head('Phần I. Lý thuyết bộ quà','Bốn cấp quà, một ngôn ngữ thiết kế') + '<div class="pyr">\n' +
 ''.join(f'<div class="pr"><div class="barbox"><div class="bar" style="width:{w}%;background:{c}"><p>{n}</p></div></div><div><h3>{t}</h3><p class="dim">{d}</p></div></div>\n' for n,w,c,t,d in tiers) +
 '</div>\n<div class="axisnote"><p>↑ Càng lên cao: ít hộp hơn, đầu tư mỗi hộp nhiều hơn</p><p>↓ Càng xuống thấp: số lượng lớn, ưu tiên thiết thực</p></div>\n')

# map
W, H = 1000, 560
pts = [('Lifestyle, văn phòng',16,28,0),('Ẩm thực nhập khẩu',32,46,0),('Sức khoẻ',36,74,0),('Đặc sản vùng miền',62,40,1),('Trải nghiệm',68,60,0),('Thủ công làng nghề',80,84,1)]
pills = ''
for t,x,y,hi in pts:
    w = int(len(t)*24*0.56 + 48)
    left = max(0, min(W - w, int(x/100*W - w/2)))
    top = int(H - y/100*H - 26)
    pills += f'<p class="pill{" hi" if hi else ""}" style="left:{left}px;top:{top}px">{t}</p>\n'
slide('t-map', 'light', head('Phần II. Thị trường','Sáu nhóm sản phẩm quà doanh nghiệp phổ biến') +
 f'<div class="maprow">\n<div class="mapbox"><div class="map">\n{pills}<p class="ax" style="left:12px;top:8px">↑ Cao cấp</p><p class="ax" style="left:12px;top:{H-44}px">Phổ thông</p></div>\n<div class="axx"><p>Thiết thực</p><p>Biểu tượng, câu chuyện →</p></div></div>\n'
 '<div class="mapside"><h3>Hộp quà hiện nay kết hợp hai, ba nhóm sản phẩm</h3>\n'
 '<div class="mlg"><p class="pillsm hi">Đỏ</p><p class="dim">Nhóm kể được câu chuyện Việt rõ nhất, đang được nhiều doanh nghiệp chọn làm điểm nhấn.</p></div>\n'
 '<div class="mlg"><p class="pillsm">Đen</p><p class="dim">Nhóm phổ biến, quen thuộc, dễ chọn nhưng dễ trùng với quà của nơi khác.</p></div>\n'
 '<p class="dim">Vị trí trên bản đồ là đánh giá định tính để thảo luận.</p></div>\n</div>\n')

BOX = [('Nắp rời âm dương','Cổ điển, chắc chắn, dễ làm nhiều cỡ.',1),('Nam châm mở sách','Phổ biến nhất ở phân khúc cao cấp.',2),('Ngăn kéo','Nhịp mở chậm, hợp đồ nhỏ tinh xảo.',2),('Mở hai cánh','Kịch tính, hợp dịp trang trọng.',3),('Gỗ, sơn mài','Thủ công, bền, dùng lại được.',3),('Gói vải','Khăn gói thành món quà thứ hai.',1)]
LV = {1:'thấp',2:'vừa',3:'cao'}
bcards = ''
for (t,d,l),s in zip(BOX, D['boxes']):
    s = re.sub(r'<svg[^>]*>', f'<svg viewBox="0 0 200 120" aria-label="Hình dáng hộp {t}" style="width:236px;height:142px;display:block">', s, 1)
    meter = ''.join(f'<div class="mt{" on" if k<=l else ""}"></div>' for k in (1,2,3))
    bcards += f'<div class="bx">{s}<h3>{t}</h3><p class="dim">{d}</p><div class="meter">{meter}<p class="mtl">Chi phí {LV[l]}</p></div></div>\n'
slide('t-boxes', 'light', head('Phần II. Thị trường','Kiểu hộp quyết định khoảnh khắc mở quà') + f'<div class="row6">\n{bcards}</div>\n')

sty = [('st1','Tối giản cao cấp','Ít màu, nhiều khoảng trống, logo dập chìm.',['#F0EEE9','#D9D2C6','#C9A45C']),('st2','Di sản, truyền thống','Hoạ tiết cổ, sơn mài, gỗ, lụa.',['#5A231D','#A8322A','#C9A45C']),('st3','Đương đại, nghệ sĩ','Hoạ sĩ vẽ riêng, mỗi năm một bộ sưu tập.',['#E9B44C','#2F5D8A','#D9634C']),('st4','Thiên nhiên, bền vững','Giấy kraft, sợi tự nhiên, màu đất.',['#B79C7A','#7E9C8E','#E7E0D2']),('st5','Công nghệ, tương lai','Ánh kim, mã QR, chip NFC dẫn tới nội dung số.',['#1B2030','#8A93A8','#C7CED9'])]
slide('t-styles', 'dark', head('Phần II. Thị trường','Năm phong cách thiết kế chủ đạo','Bộ quà được nhớ đến thường chọn một phong cách chính và mượn một chi tiết từ phong cách khác.') +
 '<div class="row5 moods">\n' + ''.join(f'<div class="mood">{ill(s,312,208)}<div class="pal">' + ''.join(f'<div style="background:{c}"></div>' for c in p) + f'</div><h3>{t}</h3><p class="dim">{d}</p></div>\n' for s,t,d,p in sty) + '</div>\n')

asia = [('Nhật Bản',[('jp1','Nghi thức gói quà','Giấy noshi, dây mizuhiki cho biết dịp tặng và người gửi.'),('jp2','Bao bì dùng lại','Khăn furoshiki, hộp gỗ kiri trở thành món đồ thứ hai.'),('jp3','Quà theo mùa','Hai mùa quà Ochugen, Oseibo. Bánh và bao bì đổi theo mùa.')]),
        ('Trung Quốc',[('cn1','Quốc triều (Guochao)','Hoạ tiết, điển tích cổ vẽ lại bằng ngôn ngữ trẻ.'),('cn2','Di sản thành sản phẩm','Bảo tàng như Cố Cung làm quà văn hoá sáng tạo.'),('cn3','Sang mà tiết chế','Quy chuẩn GB 23350-2021 giới hạn số lớp bao bì.')]),
        ('Hàn Quốc',[('kr1','Bộ quà chia cấp','“Seonmul set” mùa Seollal, Chuseok chuẩn hoá theo mức giá.'),('kr2','Khăn bojagi','Khăn chắp mảnh truyền thống, được làm mới thành bao bì.'),('kr3','Chuyển sang giấy','Bách hoá chuyển dần sang bao bì giấy, dùng lại.')])]
cols = ''
for c, items in asia:
    cols += f'<div class="acol"><p class="cty">{c}</p>\n' + ''.join(f'<div class="ai">{ill(s,150,100)}<div><h3>{t}</h3><p class="dim">{d}</p></div></div>\n' for s,t,d in items) + '</div>\n'
slide('t-asia', 'deep', head('Phần II. Thị trường','Điểm mạnh của Nhật Bản, Trung Quốc, Hàn Quốc') + f'<div class="cols3">\n{cols}</div>\n')

sw = [('#F0EEE9','Trắng mây','Gần Cloud Dancer'),('#9E3B2E','Đỏ son trầm','Tết điềm đạm'),('#C9A45C','Vàng lá','Ánh kim mờ'),('#7E9C8E','Xanh celadon','Gốm men, trà'),('#6B4A3A','Nâu mocha','Màu năm 2025'),('#130907','Cánh gián','Sơn mài Việt')]
pairs = [('#F0EEE9','Xanh VTC và trắng mây: hiện đại, sạch'),('#C9A45C','Xanh VTC và vàng lá: trang trọng'),('#9E3B2E','Xanh VTC và đỏ son: không khí Tết')]
slide('t-colors', 'dark foot', head('Phần III. Xu hướng','Tông màu lắng lại, ít phô trương') +
 '<div class="fact"><p class="bignum">2026</p><p class="factp">Lần đầu tiên Pantone chọn một sắc trắng, Cloud Dancer, làm màu của năm.</p></div>\n'
 '<div class="row6 sws">\n' + ''.join(f'<div class="sw"><div class="chip" style="background:{c}"></div><h3>{t}</h3><p class="dim">{d}</p></div>\n' for c,t,d in sw) + '</div>\n'
 '<div class="vtcrow"><div class="sw vtc"><div class="chip" style="background:#2952A2"></div><div><h3>Xanh VTC</h3><p class="dim">#2952A2, màu logo VTC</p></div></div>\n' +
 ''.join(f'<div class="pair"><div class="pc" style="background:#2952A2"></div><div class="pc" style="background:{c}"></div><p class="dim">{t}</p></div>\n' for c,t in pairs) + '</div>\n'
 '<p class="src">Nguồn: <a href="https://www.pantone.com/articles/press-releases/pantone-announces-color-of-the-year-2026-cloud-dancer">Pantone, 12/2025</a>. Màu VTC lấy từ <a href="https://commons.wikimedia.org/wiki/File:VTC_official_logo.svg">logo VTC trên Wikimedia Commons</a>, cần đối chiếu bộ nhận diện chính thức.</p>\n')

lang = [('layers','Chất liệu xúc giác','Giấy có vân, dập nổi, ép kim mờ.'),('type','Chữ làm chủ đạo','Một câu chúc sắp chữ đẹp là đủ.'),('pattern','Hoạ tiết cách điệu','Di sản vẽ lại bằng nét hiện đại.'),('brush','Minh hoạ vẽ tay','Hợp tác hoạ sĩ trong nước.'),('qr','Lớp số trên hộp giấy','QR, NFC mở video lời chúc.'),('box','Hộp có đời sống thứ hai','Thành hộp đựng đồ, khay, khung tranh.')]
slide('t-lang', 'light foot', head('Phần III. Xu hướng','Sang trọng đến từ cảm giác chạm') + '<div class="grid3">\n' +
 ''.join(f'<div class="tile">{icon(i,52,"#A8322A")}<div><h3>{t}</h3><p class="dim">{d}</p></div></div>\n' for i,t,d in lang) + '</div>\n'
 '<p class="src">Tham khảo: <a href="https://www.brandsvietnam.com/congdong/topic/xu-huong-qua-tet-2026-dich-chuyen-tu-vat-pham-sang-trai-nghiem-thuong-hieu">Brands Vietnam</a>, <a href="https://baolamdong.vn/xu-huong-qua-tang-tet-cho-khach-hang-sang-trong-2026-424133.html">Báo Lâm Đồng</a>.</p>\n')

exs = [('ex1','VIB, Việt Nam, Tết 2025','Bộ sưu tập “Trăm sông về biển lớn”','Ngân hàng hợp tác với nghệ sĩ Bùi Công Khánh làm tác phẩm giới hạn tặng khách hàng, kèm hộp đựng và thiệp giấy hạt giống.',['Minh hoạ, hợp tác nghệ sĩ','Chất liệu xúc giác: thiệp giấy hạt giống','Tác phẩm giữ lại được, có giá trị sưu tầm']),
       ('ex2','Toraya, Nhật Bản','Bánh yokan trong hộp gỗ kiri','Thương hiệu bánh truyền thống lâu đời. Các bộ quà cao cấp đặt trong hộp gỗ kiri, nhận diện chủ yếu bằng chữ.',['Chữ làm chủ đạo','Chất liệu gỗ, giấy tự nhiên','Hộp có đời sống thứ hai'])]
slide('t-lang-ex', 'dark foot', head('Phần III. Xu hướng','Hai bộ quà trên thị trường đáp ứng các tiêu chí này') + '<div class="grid2">\n' +
 ''.join(f'<div class="ex">{ill(s,330,220)}<div><p class="cty">{c}</p><h3>{t}</h3><p class="dim">{d}</p><ul class="ticks">' + ''.join(f'<li>{x}</li>' for x in li) + '</ul></div></div>\n' for s,c,t,d,li in exs) + '</div>\n'
 '<p class="src">Nguồn về VIB: <a href="https://vnbusiness.vn/vib-ket-hop-bui-cong-khanh-tang-khach-hang-tien-gui-tac-pham-doc-quyen-tram-song-ve-bien-lon.html">VnBusiness</a>, <a href="https://tapchicongthuong.vn/ngan-hang-vib-tu-thau-hieu-den-cham-vao-cam-xuc-khach-hang-131855.htm">Tạp chí Công Thương</a>.</p>\n')

items = [('cup','Trà, cà phê đặc sản'),('heart','Thực phẩm sức khoẻ'),('phones','Đồ công nghệ thiết thực'),('pen','Đồ dùng làm việc'),('vase','Sản phẩm làng nghề'),('candle','Chăm sóc bản thân'),('grid','Quà tự chọn'),('ticket','Trải nghiệm')]
slide('t-items', 'dark foot', head('Phần III. Xu hướng','Ít món hơn, dùng được hơn') +
 '<div class="shift"><p class="from">Giỏ nhiều món, chủ yếu nhập khẩu</p><x-shape kind="arrow-right" style="background:#C9A45C;width:120px;height:40px"></x-shape><p class="to">Hộp tinh gọn, gốc Việt, tốt cho sức khoẻ</p></div>\n'
 '<div class="grid4">\n' + ''.join(f'<div class="it">{icon(i,48)}<h3>{t}</h3></div>\n' for i,t in items) + '</div>\n'
 '<p class="src">Tham khảo: <a href="https://www.sggp.org.vn/xu-huong-gio-qua-tet-2026-cua-doanh-nghiep-va-nguoi-tieu-dung-hien-dai-post833632.html">Báo SGGP</a>, <a href="https://www.vcci.com.vn/tin-tuc/thi-truong-qua-tet-xu-huong-tu-chon-tu-dong-goi-duoc-quan-tam">VCCI</a>.</p>\n')

slide('t-venn', 'light', head('Phần III. Xu hướng','Bền vững và văn hoá gặp nhau ở chất liệu') +
 '<div class="venn">\n<svg viewBox="0 0 1664 600" aria-label="Hai vòng tròn giao nhau: bền vững và văn hoá" style="position:absolute;left:0;top:0;width:1664px;height:600px"><circle cx="672" cy="300" r="298" fill="#7E9C8E" fill-opacity=".28"/><circle cx="992" cy="300" r="298" fill="#A8322A" fill-opacity=".16"/></svg>\n'
 '<div class="vz" style="left:410px;top:150px;width:290px"><h3>Bền vững</h3><ul><li>Ít lớp, vừa khít vật phẩm</li><li>Giấy FSC, giấy tái chế</li><li>Mực gốc nước</li><li>Bỏ mút xốp, màng nhựa</li></ul></div>\n'
 '<div class="vz vmid" style="left:712px;top:220px;width:240px"><p>Chất liệu truyền thống VN có thể tái sử dụng nhiều lần</p></div>\n'
 '<div class="vz" style="left:990px;top:150px;width:290px"><h3>Văn hoá</h3><ul><li>Sơn mài, gốm, lụa, giấy dó</li><li>Hoạ tiết, điển tích, con giáp</li><li>Câu chuyện nghệ nhân</li><li>Vùng trồng, làng nghề</li></ul></div>\n</div>\n')

pers = [(34,'In tên người nhận','Trên hộp, thiệp, vật phẩm'),(56,'Thư tay của lãnh đạo','Một dòng viết tay'),(78,'Quà theo hồ sơ','Theo sở thích, vai trò'),(100,'Video lời chúc riêng','QR mở lời chúc cho từng đối tác')]
slide('t-pers', 'son', head('Phần III. Xu hướng','Cá nhân hoá: từ in tên đến quà cho riêng một người') + '<div class="stairs">\n' +
 ''.join(f'<div class="stair" style="height:{h}%"><h3>{t}</h3><p class="lt">{d}</p></div>\n' for h,t,d in pers) + '</div>\n<div class="axisnote lt2"><p>Cơ bản, chi phí thấp</p><p>Sâu sắc, đòi hỏi chuẩn bị →</p></div>\n')

slide('results', 'dark', head('Phần IV. Tổng hợp','Tổng hợp ý kiến','Trên bản web, trang này tự tổng hợp câu trả lời của mọi người, kèm trang lưu và xem lại từng phiên bản trả lời.'))

nx = [('1','Chốt brief','Số lượng, ngân sách, người nhận, dịp, thời hạn'),('2','Hai, ba concept','Câu chuyện, màu, kiểu hộp, vật phẩm'),('3','Mẫu thử, báo giá','Mẫu hộp thật, giá theo từng cấp'),('4','Sản xuất, trao quà','Đóng gói, cá nhân hoá, giao tận tay')]
slide('next', 'son', head('Bước tiếp theo','Từ ý kiến hôm nay đến bộ quà hoàn chỉnh') + steps(nx).replace('class="steps"','class="steps s4"'))

# ---------- ask slides ----------
src = open('/home/user/Bo-qua-VTC/deck/index.html').read()
asks_js = src[src.index('const ASKS=['):src.index('const QS={}')]
ASKS = json.loads(open('/tmp/claude-0/s/613371142504/scratchpad/sl/asks.json').read())
order_content = ['cover','agenda','survey-start','t-five','t-factors','t-roles','t-layers','t-tiers','t-map','t-boxes','t-styles','t-asia','t-colors','t-lang','t-lang-ex','t-items','t-venn','t-pers','results','next']
after = {}
for a in ASKS:
    qs = ''
    for q in a['qs']:
        hint = q.get('hint') or ('chọn một hoặc nhiều' if q['multi'] else 'chọn một')
        hint = hint[0].lower() + hint[1:]
        qs += f'<div class="q" data-k="{q["k"]}"><h3 class="qt">{q["q"]} <span class="hint">({hint})</span></h3><div class="opts">' + ''.join(f'<p class="opt" data-o="{k}">{o}</p>' for k,o in enumerate(q['opts'])) + '</div></div>\n'
    rec = ''.join(f'<li>{r}</li>' for r in a['recap'])
    slide('ask-'+a['id'], 'light ask', f'<p class="eyebrow">Câu hỏi cho ban lãnh đạo</p>\n<h2>{a["title"]}</h2>\n<div class="askrow">\n<div class="recap"><p class="rk">Điều cần nắm từ slide trước</p><ul>{rec}</ul></div>\n<div class="qs">\n{qs}</div>\n</div>\n')
    after.setdefault(a['after'], []).append('ask-'+a['id'])
order = []
for c in order_content:
    order.append(c); order += after.get(c, [])
for i in SL: assert i in order, i
for i, h in SL.items():
    open(f'{ROOT}/project/slides/{i}.html','w').write(h)
json.dump(order, open(ROOT+'/order.json','w'))
print(len(order), order)
