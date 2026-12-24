"""Conservative, explicit native PPTX geometry updates and structural regression checks."""
import argparse,json,math,re,zipfile
from pathlib import Path
from lxml import etree as E
N={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
def read(z,p):return E.fromstring(z.read(p))
def slide(n):return f'ppt/slides/slide{n}.xml'
def slidenum(s):
 m=re.fullmatch(r'ppt/slides/slide(\d+)\.xml',s);return int(m[1]) if m else None
def objects(r):
 for s in r.find('.//p:spTree',N):
  nv=s.xpath('.//p:cNvPr',namespaces=N)
  if not nv:continue
  yield nv[0].get('id'),s,nv[0]
def transform(s):
 x=s.find('p:spPr/a:xfrm',N)
 if x is None:x=s.find('p:xfrm',N)
 if x is None:return None,None
 o=x.find('a:off',N);e=x.find('a:ext',N)
 if o is None or e is None:return None,None
 return x,[int(el.get(k)) for el,k in [(o,'x'),(o,'y'),(e,'cx'),(e,'cy')]]
def canvas(z):
 s=read(z,'ppt/presentation.xml').find('p:sldSz',N);return int(s.get('cx')),int(s.get('cy'))
def texts(r):
 return [''.join(p.xpath('.//a:t/text()',namespaces=N)) for p in r.xpath('.//a:p',namespaces=N) if p.xpath('.//a:t',namespaces=N)]
def inspect(args):
 with zipfile.ZipFile(args.input) as z:
  W,H=canvas(z);cx,cy=args.canvas;data={}
  for n in sorted(filter(None,map(slidenum,z.namelist()))):
   rr=read(z,slide(n));data[str(n)]=[]
   for i,s,nv in objects(rr):
    _,xy=transform(s);row={'id':i,'type':E.QName(s).localname,'name':nv.get('name'),'hidden':nv.get('hidden')=='1','xy':[xy[j]*([cx,cy][j%2])/([W,H][j%2]) for j in range(4)] if xy else None,'text':'\n'.join(texts(s))}
    data[str(n)].append(row)
  Path(args.out).write_text(json.dumps({'canvas':args.canvas,'native_emu':[W,H],'slides':data},ensure_ascii=False,indent=2),'utf-8')
def apply(args):
 if Path(args.input).resolve()==Path(args.output).resolve():raise ValueError('Do not overwrite input')
 d=json.loads(Path(args.edits).read_text());edits={int(k):v for k,v in d['slides'].items()};assert not set(edits)&set(args.locked)
 with zipfile.ZipFile(args.input) as z,zipfile.ZipFile(args.output,'w') as dst:
  W,H=canvas(z);cw,ch=d['canvas'];assert cw>0 and ch>0;handled=set()
  for info in z.infolist():
   raw=z.read(info);n=slidenum(info.filename)
   if n in edits:
    r=E.fromstring(raw);found=set();b={i:(s,nv) for i,s,nv in objects(r)}
    for id,change in edits[n].items():
     assert id in b,(n,id);s,nv=b[id];kind=E.QName(s).localname
     assert kind in ('sp','pic','graphicFrame','cxnSp'),(n,id,kind)
     x,old=transform(s);assert x is not None,(n,id)
     vals=change['xy'];assert len(vals)==4 and all(math.isfinite(v) for v in vals)
     xy=[round(v*[W/cw,H/ch][j%2]) for j,v in enumerate(vals)]
     assert xy[2]>=0 and xy[3]>=0 and (kind=='cxnSp' or xy[2]*xy[3]>0)
     if kind=='pic':assert abs(xy[2]/xy[3]/(old[2]/old[3])-1)<.002,'Picture aspect ratio changed'
     if kind=='graphicFrame':
      if xy[2:]!=old[2:]:
       cols=s.xpath('.//a:tblGrid/a:gridCol',namespaces=N);rows=s.xpath('.//a:tbl/a:tr',namespaces=N)
       assert cols and rows,'Resize of non-table graphicFrame not supported'
       for g,factor,attr in [(cols,xy[2]/old[2],'w'),(rows,xy[3]/old[3],'h')]:
        for e in g:e.set(attr,str(round(int(e.get(attr))*factor)))
     off=x.find('a:off',N);ext=x.find('a:ext',N)
     for el,k,v in [(off,'x',xy[0]),(off,'y',xy[1]),(ext,'cx',xy[2]),(ext,'cy',xy[3])]:el.set(k,str(v))
     found.add(id)
    assert found==set(edits[n]);handled.add(n)
    assert texts(r)==texts(E.fromstring(raw))
    raw=E.tostring(r,encoding='UTF-8',xml_declaration=True,standalone=True)
   dst.writestr(info,raw)
  assert handled==set(edits),'Some requested slides do not exist'
def verify(args):
 with zipfile.ZipFile(args.before) as a,zipfile.ZipFile(args.after) as b:
  assert a.testzip() is None and b.testzip() is None,'Bad ZIP CRC'
  assert set(a.namelist())==set(b.namelist()),'Package members differ'
  changed=[n for n in a.namelist() if a.read(n)!=b.read(n)]
  allowed={slide(i) for i in args.allowed_slides}
  assert set(changed)<=allowed,('Unexpected changed parts',set(changed)-allowed)
  assert not set(changed)&{slide(i) for i in args.locked},'Protected page changed'
  for n in args.allowed_slides:
   s=slide(n);assert s in a.namelist()
   old,new=read(a,s),read(b,s)
   if n not in args.allow_text_changes:assert texts(old)==texts(new),('Text differs',n)
   for path in ['.//a:tbl','.//a:tc','.//p:pic','.//a:hlinkClick']:
    assert len(old.xpath(path,namespaces=N))==len(new.xpath(path,namespaces=N)),('Native object count changed',n,path)
  print(json.dumps({'status':'PASS','changes':changed,'protected_pages':args.locked,'boundary':'package CRC, member bytes, paragraph text and selected native object counts; visual review still required'},ensure_ascii=False,indent=2))
p=argparse.ArgumentParser();s=p.add_subparsers(dest='command',required=True)
x=s.add_parser('inspect');x.add_argument('input');x.add_argument('--out',required=True);x.add_argument('--canvas',type=int,nargs=2,default=[1920,1080]);x.set_defaults(fn=inspect)
x=s.add_parser('apply');x.add_argument('input');x.add_argument('edits');x.add_argument('output');x.add_argument('--locked',type=int,nargs='*',default=[]);x.set_defaults(fn=apply)
x=s.add_parser('verify');x.add_argument('before');x.add_argument('after');x.add_argument('--allowed-slides',type=int,nargs='*',required=True);x.add_argument('--locked',type=int,nargs='*',default=[]);x.add_argument('--allow-text-changes',type=int,nargs='*',default=[]);x.set_defaults(fn=verify)
args=p.parse_args();args.fn(args)
