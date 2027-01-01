"""Giao diện EduLend: mỗi trang gồm một đoạn HTML và JavaScript gọi API."""
STYLE = """body{font:16px/1.5 Arial,sans-serif;margin:0;background:#F4F9F6;color:#1B2A3D}
header{background:#1F5F4A;color:#fff;padding:14px 32px;display:flex;gap:22px;align-items:center}
header a{color:#fff}main{max-width:900px;margin:26px auto;padding:0 20px}
label{display:block;margin:12px 0 4px;font-weight:700}
input,select,button{font:inherit;padding:8px 12px;border:1px solid #B8C6D8;border-radius:8px}
button{background:#2C8768;color:#fff;cursor:pointer}button.off{background:#fff;color:#A8322A}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.row{display:flex;gap:16px;align-items:end}
.card{background:#fff;border:1px solid #D7E0EB;border-radius:12px;padding:16px}
[role=alert]:not(:empty){background:#FBE9E7;color:#A8322A;padding:10px 14px;border-radius:8px}
[role=status]:not(:empty){background:#E8F5EA;color:#1E6B34;padding:10px 14px;border-radius:8px}
table{width:100%;background:#fff;border-collapse:collapse}
td,th{padding:9px;border-bottom:1px solid #D7E0EB;text-align:left}"""

COMMON = """const $=s=>document.querySelector(s), vnd=n=>n.toLocaleString('vi-VN')+' đ';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function api(method,url,body){
  const r=await fetch(url,{method,headers:{'Content-Type':'application/json'},body:body&&JSON.stringify(body)});
  return {status:r.status,data:await r.json()}}
const say=(ok,text)=>{$('[role=alert]').textContent=ok?'':text;$('[role=status]').textContent=ok?text:''};
const why=d=>d.fields?Object.values(d.fields).join('. '):d.error;
const LABEL={REQUESTED:'Chờ duyệt',APPROVED:'Đã duyệt',REJECTED:'Bị từ chối',CANCELLED:'Đã hủy',BORROWED:'Đang mượn',RETURNED:'Đã trả'};
const out=$('#logout');if(out)out.onclick=async()=>{await api('POST','/api/logout');location='/login'};"""

MESSAGES = "<p role=alert></p><p role=status></p>"

LOGIN = ("Đăng nhập", f"""<h1>Đăng nhập</h1><form id=f>
<label for=username>Tên đăng nhập</label><input id=username name=username>
<label for=password>Mật khẩu</label><input id=password name=password type=password>
{MESSAGES}<button id=login>Đăng nhập</button></form>""",
"""$('#f').onsubmit=async e=>{e.preventDefault();
const r=await api('POST','/api/login',{username:$('#username').value,password:$('#password').value});
if(r.status===200)location=r.data.role==='STAFF'?'/staff':'/';else say(false,why(r.data))}""")

HOME = ("Thiết bị", f"""<h1>Thiết bị cho mượn</h1><div class=row>
<div><label for=q>Tên thiết bị</label><input id=q></div>
<div><label for=category>Nhóm</label><select id=category><option value="">Tất cả</option>
<option value=COMPUTER>Máy tính</option><option value=VIDEO>Hình ảnh</option><option value=AUDIO>Âm thanh</option></select></div>
<label><input id=available type=checkbox> Chỉ hiện thiết bị còn</label>
<button id=find>Tìm</button><a href="/rules" target=_blank>Quy định</a></div>
{MESSAGES}<div class=grid id=list></div>""",
"""const show=async()=>{const q=new URLSearchParams({q:$('#q').value,category:$('#category').value,available:$('#available').checked?1:0});
const r=await api('GET','/api/items?'+q);if(r.status!==200){$('#list').innerHTML='';return say(false,why(r.data))}
say(true,r.data.total?r.data.total+' thiết bị':'Không tìm thấy thiết bị');
$('#list').innerHTML=r.data.items.map(p=>`<article class=card data-testid=item-card><h2>${esc(p.name)}</h2>
<p>${p.active?(p.available?'Còn '+p.available:'Hết thiết bị'):'Ngừng cho mượn'}</p>
${p.active&&p.available>0?`<a href="/items/${p.id}">Mượn ${esc(p.name)}</a>`:''}</article>`).join('')};
$('#find').onclick=show;show();""")

ITEM = ("Mượn thiết bị", f"""<div class=card><h1 id=name></h1><p data-testid=available>Đang tải...</p>
<form id=f novalidate><div class=row><div><label for=quantity>Số lượng</label><input id=quantity type=number value=1></div>
<div><label for=date>Ngày nhận</label><input id=date type=date></div>
<div><label for=days>Số ngày mượn</label><input id=days type=number value=3></div></div>
<label for=purpose>Mục đích</label><input id=purpose size=50>
<div id=photobox hidden><label for=photo>Ảnh thẻ sinh viên (JPG, PNG)</label><input id=photo type=file></div>
{MESSAGES}<p><button>Gửi yêu cầu</button></p></form></div>""",
"""const id=+location.pathname.split('/').pop();
const pad=n=>String(n).padStart(2,'0'), day=d=>`${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;
$('#date').value=day(new Date());
async function load(){const {status,data:p}=await api('GET','/api/items/'+id);
if(status!==200){$('#name').textContent=p.error;$('#f').hidden=true;return}
$('#name').textContent=p.name;$('#photobox').hidden=p.level!=='HIGH';
$('[data-testid=available]').textContent=p.available?'Còn '+p.available:'Hết thiết bị'}load();
const read=f=>new Promise(ok=>{const r=new FileReader();r.onload=()=>ok({name:f.name,content:r.result.split(',')[1]||''});r.readAsDataURL(f)});
$('#f').onsubmit=async e=>{e.preventDefault();const f=$('#photo').files[0];
const r=await api('POST','/api/loans',{item_id:id,quantity:+$('#quantity').value,date:$('#date').value,days:+$('#days').value,
purpose:$('#purpose').value,photo:f?await read(f):null});
say(r.status===201,r.status===201?`Đã gửi phiếu #${r.data.id}. Đặt cọc: ${vnd(r.data.deposit)}`:why(r.data));load()};""")

LOANS = ("Phiếu mượn của tôi", f"""<h1>Phiếu mượn của tôi</h1>{MESSAGES}<table><thead><tr><th>Mã<th>Thiết bị<th>SL<th>Nhận<th>Hạn trả<th>Đặt cọc<th>Trạng thái<th></tr></thead>
<tbody id=rows></tbody></table>""",
"""async function draw(){const d=(await api('GET','/api/loans')).data;
$('#rows').innerHTML=d.items.map(b=>`<tr data-testid=loan-row><td>#${b.id}<td>${esc(b.item)}<td>${b.quantity}<td>${b.date}<td>${b.due}<td>${vnd(b.deposit)}
<td data-testid=state>${LABEL[b.status]}<td>${['REQUESTED','APPROVED'].includes(b.status)?`<button class=off data-id=${b.id}>Hủy</button>`:''}</tr>`).join('')}
$('#rows').onclick=async e=>{const id=e.target.dataset.id;if(!id||!confirm('Hủy phiếu #'+id+'?'))return;
const r=await api('POST',`/api/loans/${id}/cancel`);say(r.status===200,r.status===200?'Đã hủy phiếu #'+id:why(r.data));draw()};draw()""")

STAFF = ("Quản lý phiếu mượn", f"""<h1>Quản lý phiếu mượn</h1>{MESSAGES}<table><thead><tr><th>Mã<th>Sinh viên<th>Thiết bị<th>SL<th>Hạn trả<th>Trạng thái<th>Phí trễ<th></tr></thead>
<tbody id=rows></tbody></table>""",
"""const BUTTONS={REQUESTED:[['approve','Duyệt'],['reject','Từ chối']],APPROVED:[['handover','Giao thiết bị']],BORROWED:[['return','Nhận lại']]};
async function draw(){const d=(await api('GET','/api/loans')).data;
$('#rows').innerHTML=d.items.map(b=>`<tr data-testid=loan-row><td>#${b.id}<td>${esc(b.user)}<td>${esc(b.item)}<td>${b.quantity}<td>${b.due}
<td data-testid=state>${LABEL[b.status]}<td>${vnd(b.late_fee)}<td>${(BUTTONS[b.status]||[]).map(([a,t])=>`<button data-url="/api/loans/${b.id}/${a}">${t}</button>`).join(' ')}</tr>`).join('')}
$('#rows').onclick=async e=>{const url=e.target.dataset.url;if(!url)return;const r=await api('POST',url);
say(r.status===200,r.status===200?'Đã cập nhật':why(r.data));draw()};draw()""")

RULES = ("Quy định", """<h1>Quy định mượn thiết bị</h1><ul><li>Mỗi sinh viên giữ tối đa 3 thiết bị, mượn từ 1 đến 14 ngày.</li>
<li>Thiết bị giá trị cao cần ảnh thẻ sinh viên.</li><li>Trả trễ bị tính phí theo ngày.</li></ul>""", "")

PAGES = {"/": HOME, "/login": LOGIN, "/loans": LOANS, "/staff": STAFF, "/rules": RULES}


def page_html(path, user):
    if path.startswith("/items/") and path.split("/")[-1].isdigit():
        title, body, js = ITEM
    elif path in PAGES:
        title, body, js = PAGES[path]
    else:
        return None
    links = '<a href="/">Thiết bị</a><a href="/loans">Phiếu mượn của tôi</a>'
    if user and user["role"] == "STAFF":
        links = '<a href="/staff">Phiếu mượn</a>'
    account = (f'<span data-testid=user>{user["name"]}</span><button id=logout>Đăng xuất</button>'
               if user else '<a href="/login">Đăng nhập</a>')
    return (f'<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>{title} · EduLend</title>'
            f'<link rel="icon" href="data:,"><style>{STYLE}</style></head>'
            f"<body><header><b>EduLend</b>{links}{account}</header>"
            f"<main>{body}</main><script>{COMMON}\n{js}</script></body></html>")
