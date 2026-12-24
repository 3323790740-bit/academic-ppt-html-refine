"""Build a neutral visual template, not a presentation with invented research content."""
from pathlib import Path
from pptx import Presentation
from pptx.util import Emu,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR,PP_ALIGN
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn
import argparse
p=argparse.ArgumentParser();p.add_argument('output');arg=p.parse_args()
d=Presentation();d.slide_width=Emu(12192000);d.slide_height=Emu(6858000)
d.core_properties.author='';d.core_properties.last_modified_by='';d.core_properties.title='学术汇报匿名模板';d.core_properties.subject='通用可编辑版式';d.core_properties.comments=''
C=lambda c:RGBColor.from_string(c)
E=lambda n:Emu(round(n*6350))
primary='0E34AE';blue='4472C4';red='C00000'
def shape(s,x,y,w,h,fill=None,line=None,dash=False,kind=MSO_SHAPE.RECTANGLE):
 t=s.shapes.add_shape(kind,E(x),E(y),E(w),E(h))
 if fill:t.fill.solid();t.fill.fore_color.rgb=C(fill)
 else:t.fill.background()
 if line:
  t.line.color.rgb=C(line);t.line.width=Pt(1)
  if dash:t.line.dash_style=MSO_LINE_DASH_STYLE.DASH
 else:t.line.fill.background()
 return t
def txt(s,t,x,y,w,h,size=18,bold=False,c='000000',align=PP_ALIGN.LEFT):
 sh=s.shapes.add_textbox(E(x),E(y),E(w),E(h));tf=sh.text_frame;tf.clear();tf.margin_left=tf.margin_right=E(0);tf.margin_top=tf.margin_bottom=E(0);tf.vertical_anchor=MSO_ANCHOR.MIDDLE;tf.word_wrap=True
 p=tf.paragraphs[0];p.alignment=align;r=p.add_run();r.text=t;r.font.name='Microsoft YaHei';r.font.size=Pt(size);r.font.bold=bold;r.font.color.rgb=C(c)
 rPr=r._r.get_or_add_rPr();ea=OxmlElement('a:ea');ea.set('typeface','Microsoft YaHei');rPr.append(ea)
 return sh
def base(title,section='章节标题'):
 s=d.slides.add_slide(d.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=C('FFFFFF')
 shape(s,0,0,1920,18,primary);shape(s,0,126,1920,3,'4E83B0');shape(s,0,1056,1920,24,primary)
 for x,c in [(36,'4D84BB'),(67,'72BBD0'),(97,'E6B43C')]:shape(s,x,47,21,44,c,kind=MSO_SHAPE.CHEVRON)
 txt(s,title,153,28,1370,90,29,True);txt(s,section,1520,37,311,62,14,True,align=PP_ALIGN.RIGHT)
 txt(s,'[来源／引用，用真实资料替换]',92,1004,1580,41,11)
 txt(s,f'{len(d.slides):02d} / 08',1708,1004,123,41,11,align=PP_ALIGN.RIGHT);return s
def sub(s,t='[本页核心观点]'):
 shape(s,71,153,8,46,primary);txt(s,t,92,145,1735,64,19)
def placeholder(s,x,y,w,h,label='[原始图件：按比例放置]'):
 shape(s,x,y,w,h,'F4F7FA','9DB2C8');txt(s,label,x+15,y+15,w-30,h-30,17,False,'52677C',PP_ALIGN.CENTER)
def frame(s,x,y,w,h,title,body,dash=False):
 shape(s,x,y,w,h,None,blue,dash);txt(s,title,x+18,y+11,w-36,61,18,True)
 txt(s,body,x+18,y+77,w-36,h-89,16)
# 01 cover
s=d.slides.add_slide(d.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=C('FFFFFF')
shape(s,0,0,1920,18,primary);shape(s,0,1056,1920,24,primary);shape(s,90,263,15,270,primary)
txt(s,'学术汇报题目',135,235,1090,160,40,True);txt(s,'[副标题或研究问题]',135,411,1090,90,25,c='263D5E');txt(s,'汇报人：__________    日期：__________',135,806,1090,80,18);placeholder(s,1245,190,585,746,'[主题图件占位]')
# 02 outline
s=base('汇报提纲','目录')
for j,title in enumerate(['研究背景与问题','核心方法与技术','案例与实验结果','讨论与评价','总结与参考文献']):
 y=226+j*149
 shape(s,116,y,108,117,primary);txt(s,f'{j+1:02d}',116,y,108,117,24,True,'FFFFFF',PP_ALIGN.CENTER)
 txt(s,title,265,y,800,61,23,True);txt(s,'[本章节的内容提示]',265,y+61,1450,50,16,c='4C4C4C')
# 03 illustration with three peer frames
s=base('图文组合：工程机理');sub(s)
placeholder(s,90,240,1120,640);txt(s,'[图题与来源]',90,892,1120,59,14,align=PP_ALIGN.CENTER)
for j in range(3):frame(s,1237,240+j*236,593,215,f'[要点 {j+1}]','[简短专业解释和技术依据]')
# 04 comparative images
s=base('两期影像／方案对比');sub(s)
for j,x in enumerate([90,822]):
 placeholder(s,x,263,700,590,f'[对照图 {j+1}]');txt(s,'[对应时段或方案名称]',x,865,700,70,17,True,align=PP_ALIGN.CENTER)
for j in range(3):frame(s,1550,263+j*205,280,187,f'[结论{j+1}]','[简要说明]',True)
# 05 technical flow
s=base('核心技术体系');sub(s)
for j in range(3):
 x=105+j*580;frame(s,x,295,535,455,f'[阶段{j+1}]','[输入、方法、技术指标和结果]')
 if j<2:shape(s,x+540,465,36,70,'7D9DC5',kind=MSO_SHAPE.RIGHT_ARROW)
txt(s,'[说明工程流程中的必要约束或效果评价指标]',105,815,1710,85,19,True)
# 06 3-line native table
s=base('技术条件与评价指标');sub(s)
ts=s.shapes.add_table(5,3,E(92),E(274),E(1736),E(560));table=ts.table
for i in range(5):
 for j in range(3):
  cell=table.cell(i,j);cell.text=['技术／对象','关键条件','证据／指标'][j] if i==0 else '[填写真实信息]'
  cell.fill.solid();cell.fill.fore_color.rgb=C('E2E9F3' if i==0 else 'FFFFFF')
  cell.vertical_anchor=MSO_ANCHOR.MIDDLE
  for pp in cell.text_frame.paragraphs:
   pp.alignment=PP_ALIGN.CENTER
   for run in pp.runs:run.font.name='Microsoft YaHei';run.font.size=Pt(19);run.font.bold=i==0;run.font.color.rgb=C('000000')
  pr=cell._tc.get_or_add_tcPr()
  for side in ['lnT','lnB','lnL','lnR']:
   for old in pr.findall(qn('a:'+side)):pr.remove(old)
   ln=OxmlElement('a:'+side);ln.set('w','25400' if i in (0,4) else '12700')
   show=(side=='lnT' and i==0) or (side=='lnB' and i in (0,4))
   if show:
    fill=OxmlElement('a:solidFill');col=OxmlElement('a:srgbClr');col.set('val',primary);fill.append(col);ln.append(fill)
   else:ln.append(OxmlElement('a:noFill'))
   pr.append(ln)
txt(s,'[对照条件、观测范围与相关必要限制]',90,872,1730,83,16)
# 07 evidence & KPI
s=base('工程案例：原图与关键数据');sub(s)
placeholder(s,90,230,1144,403);txt(s,'[实际图件及出处]',90,641,1144,50,14,align=PP_ALIGN.CENTER)
txt(s,'[统一评价口径与单位]',90,704,1144,52,20,True)
for j,x in enumerate([90,676]):
 shape(s,x,766,558,185,None,blue)
 txt(s,f'[工况{j+1}]',x,775,558,57,17,True,align=PP_ALIGN.CENTER)
 txt(s,'[数值]',x,824,558,72,30,True,red,PP_ALIGN.CENTER)
 txt(s,'[分项或单位]',x,903,558,42,14,align=PP_ALIGN.CENTER)
placeholder(s,1260,230,570,674,'[对应实测／数值模拟图]')
txt(s,'[图题]',1260,910,570,48,14,align=PP_ALIGN.CENTER)
# 08 bibliography
s=base('参考文献','参考文献')
for j in range(4):
 y=205+j*190
 txt(s,f'[{j+1:02d}]',100,y,105,68,20,True,primary)
 txt(s,'[真实文献题名／可添加DOI链接]',220,y,1590,70,20,True)
 txt(s,'[作者]　[期刊]　[年份、卷期、页码]',220,y+72,1590,63,15)
 if j<3:shape(s,100,y+175,1720,2,'CCD6E1')
d.save(arg.output)
print('Generated 8 anonymous, native editable slide layouts.')
