"""Cập nhật news.json.
  python3 update.py them.json                 thêm tin từ file (mảng JSON), cập nhật giờ
  python3 update.py them.json news.txt meta.txt   như trên, kèm đồng bộ với bản xuất từ trang Claude
Tin trùng link, thiếu trường hoặc sai định dạng sẽ bị bỏ và được in ra."""
import json,re,sys,time,datetime
from urllib.parse import urlsplit
CAT={'asus','laptop','pc','game','windows','tips'}
KIND={'official','leak','review','news','guide'}
TOPIC={'pin','mat','hieunang','manhinh','thaotac','loi'}
F=('title','summary','url','source','date','cat','kind','topic')
def key(u):
    x=urlsplit(u or '');return re.sub(r'^(www|m|amp)\.','',x.netloc.lower())+x.path.rstrip('/').lower()
def load(p):
    out=[]
    for l in open(p,encoding='utf-8'):
        i=l.find('{')
        if i<0: continue
        try: d=json.loads(l[i:])
        except ValueError: continue
        if 'id' in d and 'data' in d: out.append(d)
    return out
def bad(x,today):
    for f in ('title','summary','url','source','cat','kind'):
        if not isinstance(x.get(f),str) or not x[f].strip(): return 'thiếu '+f
    if not x['url'].startswith('https://'): return 'link không hợp lệ'
    if x['cat'] not in CAT or x['kind'] not in KIND: return 'cat hoặc kind sai'
    d=x.get('date') or ''
    if x['cat']=='tips':
        if x.get('topic') not in TOPIC: return 'topic sai'
        if not d: return ''
    try: day=datetime.date.fromisoformat(d)
    except ValueError: return 'ngày sai'
    if day>today: return 'ngày ở tương lai'
    if x['cat']!='tips' and (today-day).days>10: return 'tin cũ hơn 10 ngày'
    return ''
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)))
old=json.load(open('news.json',encoding='utf-8'))
items={key(x['url']):x for x in old['items']}
start=len(items)
hidden=set()
try: hidden={key(l.strip()) for l in open('an.txt',encoding='utf-8') if l.strip().startswith('http')}
except FileNotFoundError: pass
if len(sys.argv)>3:
    for d in load(sys.argv[2]):
        x=d['data']; k=key(x.get('url'))
        if x.get('hidden'): hidden.add(k)
        else: items.setdefault(k,{'id':d['id'],**{f:x[f] for f in F if f in x}})
add=0
for n,x in enumerate(json.load(open(sys.argv[1],encoding='utf-8')),1):
    k=key(x.get('url')); why=bad(x,now.date()) or ('đã có' if k in items else 'đã ẩn' if k in hidden else '')
    if why: print('BỎ:',why,'|',x.get('title')); continue
    items[k]={'id':now.strftime('r%Y%m%d%H%M')+'-'+str(n),**{f:x[f].strip() for f in F if isinstance(x.get(f),str)}}; items[k].setdefault('date',''); add+=1
out=[x for k,x in items.items() if k not in hidden]
assert len(out)>=20,'quá ít tin, dừng lại'
out.sort(key=lambda x:x.get('date') or '',reverse=True)
out=out[:300]+[x for x in out[300:] if x.get('cat')=='tips']
J=lambda x:json.dumps(x,ensure_ascii=False)
open('news.json','w',encoding='utf-8').write('{"last":%s,\n"event":%s,\n"items":[\n%s\n]}\n'%(J({'at':int(time.time()*1000)}),J(old.get('event')),',\n'.join(map(J,out))))
print(f'Thêm {add} tin, tổng {len(out)} (trước đó {start})')
