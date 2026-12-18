"""Build static fonts from upstream variable OFL files. Prerequisite: fonttools."""
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
source=Path(sys.argv[1]) if len(sys.argv)>1 else root/'.work/sdk'
text=set(''.join(chr(i) for i in range(32,127))+'１２３４５６７８９０，。？《》「」【】￥％｜．、·…—×÷－＋−↑↓→←↔℃°“”‘’： ／！（）〈〉±–')
for f in [*root.glob('ui/*.gd'),*root.glob('scenes/**/*.gd'),*root.glob('sim/*.gd'),*root.glob('data/*.json')]:
    text.update(f.read_text())
for i in range(0x4e00,0xa000):
    try: chr(i).encode('gb2312')
    except UnicodeEncodeError: continue
    text.add(chr(i))
# NorthPost keeps its figure styles: lining by default, onum for dates and
# prose, tnum for table columns. NorthPress is Xiangcui Kesong for headings.
FIGURES=['onum','lnum','pnum','tnum']
for name,w,alias,extra in [('NotoSerifSC',700,'NorthSerif',[]),('NotoSansSC',490,'NorthText',[]),('Cinzel',600,'NorthDial',[]),('NotoSerifSC',610,'NorthHeading',[]),('Zhuque',0,'NorthPost',FIGURES),('Kesong',0,'NorthPress',[])]:
    if len(sys.argv)>2 and alias not in sys.argv[2:]:continue
    font=TTFont(source/(name+'.ttf'))
    opt=subset.Options()
    opt.name_IDs=['*']
    opt.name_languages=['*']
    opt.layout_features+=extra
    obj=subset.Subsetter(opt)
    obj.populate(text=''.join(sorted(text)))
    obj.subset(font)
    if w:instantiateVariableFont(font,{'wght':w},inplace=True)
    for n in font['name'].names:
        if n.nameID in (1,3,4,6,16):n.string=alias.encode(n.getEncoding())
    font.save(root/f'art/fonts/{alias}.ttf')
    print(alias,len(font.getBestCmap()))
