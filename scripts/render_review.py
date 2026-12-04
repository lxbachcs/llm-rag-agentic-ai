"""Render contact sheets, detail pages, and a simple PDF text-bound audit."""
from pathlib import Path
import argparse,json
import pymupdf
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--pdf',default='output/pdf/llm-rag-agentic-ai.pdf')
p.add_argument('--out-dir',default='tmp/pdfs/review')
p.add_argument('--report',default='audit/pdf-mechanical.json')
p.add_argument('--details',default='1,7,10,30,35,40,45,50,55')
a=p.parse_args()
doc=pymupdf.open(ROOT/a.pdf)
out=ROOT/a.out_dir;out.mkdir(parents=True,exist_ok=True)
issues=[]
thumbs=[]
for i,page in enumerate(doc):
    for block in page.get_text('blocks'):
        x0,y0,x1,y1,*_=block
        if x0 < -1 or y0 < -1 or x1 > page.rect.width+1 or y1 > page.rect.height+1:
            issues.append({'page':i+1,'bbox':[x0,y0,x1,y1]})
    pix=page.get_pixmap(matrix=pymupdf.Matrix(.47,.47),alpha=False)
    im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
    tile=Image.new('RGB',(270,345),'#eeeeee')
    tile.paste(im,((270-im.width)//2,20))
    ImageDraw.Draw(tile).text((10,4),str(i+1),fill='black')
    thumbs.append(tile)
for start in range(0,len(thumbs),12):
    sheet=Image.new('RGB',(810,1380),'white')
    for j,im in enumerate(thumbs[start:start+12]):sheet.paste(im,((j%3)*270,(j//3)*345))
    sheet.save(out/f'contact-{start//12+1:02}.png')
for page_n in map(int,a.details.split(',')):
    if 1<=page_n<=len(doc):
        doc[page_n-1].get_pixmap(matrix=pymupdf.Matrix(1.4,1.4)).save(out/f'detail-{page_n:03}.png')
report={'pdf':a.pdf,'pages':len(doc),'text_blocks_outside_physical_page':issues,
        'contact_sheets':(len(doc)+11)//12,'scope':'mechanical bounds check and rendered artifacts; human/model visual review is recorded separately'}
(ROOT/a.report).write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
