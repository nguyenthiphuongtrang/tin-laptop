import json,sys
F=('title','summary','url','source','date','cat','kind','topic')
def load(p):
    out=[]
    for l in open(p,encoding='utf-8'):
        i=l.find('{')
        if i<0: continue
        try: d=json.loads(l[i:])
        except ValueError: continue
        if 'id' in d and 'data' in d: out.append(d)
    return out
news,meta=load(sys.argv[1]),{d['id']:d['data'] for d in load(sys.argv[2])}
items=[{'id':d['id'],**{k:d['data'][k] for k in F if k in d['data']}} for d in news if not d['data'].get('hidden')]
assert len(items)>=20,'qua it tin, dung lai'
items.sort(key=lambda x:x.get('date') or '',reverse=True)
items=items[:300]+[x for x in items[300:] if x.get('cat')=='tips']
open(sys.argv[3],'w',encoding='utf-8').write('{"last":%s,\n"event":%s,\n"items":[\n%s\n]}\n'%(json.dumps(meta.get('last')),json.dumps(meta.get('event'),ensure_ascii=False),',\n'.join(json.dumps(x,ensure_ascii=False) for x in items)))
print(len(news),'docs',len(items),'items')
