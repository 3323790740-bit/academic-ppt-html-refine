"""Replace only explicitly changed PDF preview pages with actual slide renders; preserve external URI links."""
import argparse
from pathlib import Path
import fitz
p=argparse.ArgumentParser();p.add_argument('before');p.add_argument('after');p.add_argument('pages',nargs='+');a=p.parse_args()
assert Path(a.before).resolve()!=Path(a.after).resolve()
changes={}
for arg in a.pages:
 n,f=arg.split('=',1);i=int(n)-1;assert i not in changes;changes[i]=f
with fitz.open(a.before) as base, fitz.open(a.before) as d:
 for j,f in sorted(changes.items()):
  assert 0<=j<len(base);old=base[j];links=old.get_links()
  assert all(l['kind']==fitz.LINK_URI for l in links),'Non-URI link: export PDF natively instead'
  assert not list(old.annots() or []),'Page has annotations: export natively'
  pix=fitz.Pixmap(f);assert abs((pix.width/pix.height)/(old.rect.width/old.rect.height)-1)<.005,'Slide image aspect ratio differs'
  with fitz.open() as q:
   page=q.new_page(width=old.rect.width,height=old.rect.height);page.insert_image(page.rect,filename=f)
   d.delete_page(j);d.insert_pdf(q,start_at=j)
  for link in links:d[j].insert_link({k:v for k,v in link.items() if k not in ('xref','id')})
 d.save(a.after,garbage=4,deflate=True)
 with fitz.open(a.after) as after:
  assert len(base)==len(after)
  for i in range(len(base)):
   assert [l.get('uri') for l in base[i].get_links()]==[l.get('uri') for l in after[i].get_links()]
   if i not in changes:assert base[i].get_pixmap(matrix=fitz.Matrix(.5,.5)).samples==after[i].get_pixmap(matrix=fitz.Matrix(.5,.5)).samples
 print('PASS: unchanged pages pixel-identical and external URI links retained.')
