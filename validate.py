from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,unquote
from collections import Counter
import json
from content import SERVICES
from editorial import STORIES, PHOTO_CAPTIONS, SERVICE_PHOTOS
from experience import HERO_CHAPTERS, STUDIO_PHASES, INSPECT_TOPICS, MATERIAL_ROLES
class Parser(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.links=[];self.h1=0;self.img=0;self.details=0;self.images=[];self.controls=[];self.workflow_modes=[];self.workflow_panels=[];self.palette_tabs=[];self.interactions=Counter();self.gallery_refs=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'id' in d:self.ids.append(d['id'])
        if tag=='h1':self.h1+=1
        if tag=='img':
            self.img+=1;self.images.append(d)
        if d.get('data-workflow-mode'):self.workflow_modes.append(d['data-workflow-mode'])
        if d.get('data-workflow-panel'):self.workflow_panels.append((d['data-workflow-panel'],'hidden' in d))
        if d.get('data-material-tab'):self.palette_tabs.append(d['data-material-tab'])
        if d.get('aria-controls'):self.controls.extend(d['aria-controls'].split())
        for attr in ('data-slide-to','data-inspect-topic','data-stage-example','data-stage-picture','data-color-lens','data-palette-swatch','data-chapter-link','data-process-index'):
            if attr in d:self.interactions[attr]+=1
        if d.get('data-gallery') and d.get('data-photo-id'):self.gallery_refs.append((d['data-gallery'],d['data-photo-id']))
        if tag=='details':self.details+=1
        for k in ('href','src','poster','data-src','data-preview-src','srcset'):
            if tag in ('a','img','script','link','source','video') and d.get(k):
                v=d[k]
                if k=='srcset':v=v.split(',')[0].split()[0]
                self.links.append((tag,v))
D=Path(__file__).resolve().parent/'docs'
parsed={}
for f in D.rglob('index.html'):
    p=Parser();p.feed(f.read_text());parsed[f.resolve()]=p
errors=[]
image_dims=json.loads((D.parent/'image-dimensions.json').read_text())
image_refs=0
for file,wh in image_dims.items():
    assert (D/file).is_file(),file
    assert len(wh)==2 and min(wh)>0,(file,wh)
for f,p in parsed.items():
    for img in p.images:
        src=img.get('src','')
        if not src or urlsplit(src).scheme:continue
        path=str((f.parent/unquote(src)).resolve().relative_to(D))
        if path not in image_dims:errors.append((str(f.relative_to(D)),path,'missing image dimensions'));continue
        image_refs+=1
        if (img.get('width'),img.get('height'))!=tuple(map(str,image_dims[path])):
            errors.append((str(f.relative_to(D)),path,'incorrect intrinsic aspect ratio'))
    for control in p.controls:
        if control not in p.ids:errors.append((str(f.relative_to(D)),control,'missing controlled element'))
    if p.h1!=1:errors.append((str(f.relative_to(D)),'h1 count',p.h1))
    for i,n in Counter(p.ids).items():
        if n>1:errors.append((str(f.relative_to(D)),'duplicate id',i))
    for tag,v in p.links:
        u=urlsplit(v)
        if u.scheme or u.netloc:continue
        t=(f.parent/unquote(u.path)).resolve() if u.path else f
        if t.is_dir():t/= 'index.html'
        if not t.is_file():errors.append((str(f.relative_to(D)),v,'missing file'))
        elif u.fragment and t in parsed and unquote(u.fragment) not in parsed[t].ids:errors.append((str(f.relative_to(D)),v,'missing anchor'))
    print(str(f.relative_to(D)),len(p.ids),'ids',p.img,'images',p.details,'disclosures')
assets=json.loads((D.parent/'assets.json').read_text())
for group,items in assets['portfolio'].items():
    if len(items)!=20:errors.append((group,'expected 20 photos',len(items)))
    for x in items:
        for k in ['src','thumb']:
            if not (D/x[k]).is_file():errors.append((group,'missing asset',x[k]))
for s in SERVICES:
    cover=assets['services'][s['key']]['cover']
    if not (D/cover).is_file():errors.append((s['key'],'missing cover',cover))
    for x in assets['services'][s['key']]['examples']:
        for k in ('src','thumb'):
            if not (D/x[k]).is_file():errors.append((s['key'],'missing example',x[k]))
assert len(SERVICES)==12
assert len(parsed)==16
assert len(STORIES)==8
assert sum(len(s['numbers']) for s in STORIES)==40
assert len({(s['group'],n) for s in STORIES for n in s['numbers']})==40
assert sum(len(v) for v in PHOTO_CAPTIONS.values())==40
assert sum(len(v) for v in SERVICE_PHOTOS.values())==36
for s in STORIES:
    if not (D/'projects'/s['id']/'index.html').is_file():
        errors.append((s['id'],'missing series page'))
raw=(D/'assets'/'data.js').read_text()
data=json.loads(raw.removeprefix("window.LF_DATA = ").strip().removesuffix(";"))
assert len(data["photos"])==76
for pid,it in data["photos"].items():
    if not it.get("caption") or not it.get("title"):errors.append((pid,"missing individual caption"))
    for field in ("src","thumb"):
        if not (D/it[field]).is_file():errors.append((pid,"missing local image",it[field]))
for s in STORIES:
    gal=data["gallery"][s["id"]]
    assert len(gal)==len(s["numbers"])
    assert gal[0]["number"]==s["cover"]
    f=(D/"projects"/s["id"]/"index.html").resolve()
    ids=set(parsed[f].ids)
    for photo in gal:
        if ("photo-"+photo["id"]) not in ids:errors.append((s["id"],"missing photograph",photo["id"]))
home=parsed[(D/'index.html').resolve()]
assert set(home.workflow_modes)=={'plan','volume','color','compare'}
assert dict(home.workflow_panels)=={'plan':True,'volume':True,'color':True,'compare':False}
assert set(home.palette_tabs)=={'warm','green','wine'}
expected={'data-slide-to':3,'data-inspect-topic':9,'data-stage-example':9,'data-stage-picture':9,'data-color-lens':2,'data-palette-swatch':15,'data-chapter-link':7,'data-process-index':1}
assert home.interactions==Counter(expected),(home.interactions,expected)
assert len(data['hero_chapters'])==len(HERO_CHAPTERS)==3
assert data['inspect_topics']==json.loads(json.dumps(INSPECT_TOPICS))
for ph in STUDIO_PHASES:
    assert len(ph['examples'])==3
    for pid,_,_,_ in ph['examples']:
        assert pid in data['photos'],pid
for t in INSPECT_TOPICS:
    for side in ('volume','color'):
        assert all(0<float(x.rstrip('%'))<100 for x in t[side][:2])
gallery_ids={key:{item['id'] for item in group} for key,group in data['gallery'].items()}
for f,p in parsed.items():
    for gallery,pid in p.gallery_refs:
        if gallery not in gallery_ids or pid not in gallery_ids[gallery]:
            errors.append((str(f.relative_to(D)),gallery,pid,'missing gallery item'))
assert not errors, errors
print('PASS: 3 hero scenes, 9 photographed stage examples, 9 comparison controls, 2 color modes, 15 material swatches, 7 chapter links, valid gallery references.')
print(f'PASS: image dimensions for {image_refs} references; three explained design phases and the side-by-side comparison, three material palettes and all interaction targets.')
print('PASS: 16 pages, 8 visual series, 40 portfolio photos, 36 service examples, 12 services; all local links, assets and anchors resolve.')
