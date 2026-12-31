import subprocess,json,pandas as pd,re,os
R='jl/prop/'; P=pd.read_pickle('jl/data/reg.pkl').set_index('id'); B=json.load(open('jl/data/block.json')); fx=lambda s:s.replace('one-season crops or fallow','one crop or fallow').replace('crops in both seasons','two crops').replace('bare ground','bare')
T='| Plot | Acres | Centre (N, E) | Now | Proposed |\n|:---|---:|:------|:------------|:------------|\n'+'\n'.join(f"| {i} | {P.acres[i]:.1f} | {P.lat[i]:.4f}, {P.lon[i]:.4f} | {fx(P.Now[i])} | {P.Becomes[i]} |" for i in B)+f"\n| **Total** | **{P.acres[B].sum():.1f}** | | | |"
b=open(R+'body.md').read().replace('@@PLOTS@@',T); l=open(R+'letter.md').read(); print('words',len(b.split()),'dashes',re.findall('.{15}[—–].{15}',b+l))
open(R+'all.md','w').write(l+'\n\n'+b); X='markdown+pipe_tables+fenced_divs+header_attributes+implicit_figures+escaped_line_breaks'
h=subprocess.run(['pandoc','-f',X,'-t','html5','--wrap=none',R+'all.md'],capture_output=True,text=True,check=True).stdout; h=re.sub(r'<figcaption[^>]*>','<figcaption>',h); h=re.sub(r'(<img[^>]*?)alt="[^"]*"',r'\1alt=""',h)
f=os.path.abspath('jl/fonts'); css="""@font-face{font-family:S;src:url(file://%s/STIXTwoText.ttf);font-weight:400 700}@font-face{font-family:S;font-style:italic;src:url(file://%s/STIXTwoText-Italic.ttf);font-weight:400 700}
@page{size:A4;margin:24mm 23mm 23mm}body{font:10.6pt/1.42 S,serif;color:#111;margin:0;hyphens:auto}p{margin:0 0 7pt;text-align:justify}a{color:#1d4668;text-decoration:none}
.letter p{text-align:left;margin-bottom:10pt}.letter{break-after:page;font-size:10.8pt}.title{margin:0 0 14pt}.title h1{font-size:23pt;font-weight:500;line-height:1.15;margin:0 0 5pt}.title p{text-align:left}.sub p{font-size:12.5pt;font-style:italic;margin:0 0 10pt}
.abstract{border-top:.7pt solid #111;border-bottom:.7pt solid #111;padding:8pt 0 2pt;margin:0 0 14pt;font-size:10pt}h2{font-size:13.5pt;font-weight:600;margin:17pt 0 5pt;break-after:avoid}h3{font-size:11pt;font-weight:500;font-style:italic;margin:10pt 0 3pt;break-after:avoid}h2.fresh,h2.annex{break-before:page}
ul,ol{margin:0 0 8pt;padding-left:16pt}li{margin-bottom:3pt}li p{margin:0 0 3pt}figure{margin:11pt 0 13pt;break-inside:avoid}figure img{width:100%%;display:block}figure img[src*=network]{width:76%%;margin:0 auto}figure img[src*=time],figure img[src*=budget]{width:96%%;margin:auto}figcaption{font-size:9pt;line-height:1.35;margin-top:5pt}
table{width:100%%;border-collapse:collapse;font-size:9.2pt;line-height:1.3;margin:0 0 12pt;border-top:.9pt solid #111;border-bottom:.9pt solid #111;font-variant-numeric:lining-nums tabular-nums;hyphens:manual}th{font-weight:600;border-bottom:.5pt solid #111;text-align:left;vertical-align:bottom}td,th{padding:2.4pt 8pt 2.4pt 0;vertical-align:top}td:last-child,th:last-child{padding-right:0}tr{break-inside:avoid}thead{display:table-header-group}.tcap{break-after:avoid;font-size:9pt}.tcap p{margin:9pt 0 4pt}.refs{font-size:9.2pt}.refs li,.refs p{text-align:left;overflow-wrap:anywhere}"""%(f,f)
open(R+'p.html','w').write(f'<!doctype html><html lang="en-GB"><meta charset="utf-8"><title>Restoring Jallo Forest and Rakh Tehra</title><style>{css}</style><body>{h}</body></html>')
js="const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);await p.evaluate(()=>document.fonts.ready);await p.pdf({path:process.argv[3],preferCSSPageSize:true,printBackground:true,displayHeaderFooter:true,headerTemplate:'<i></i>',footerTemplate:'<div style=\"font:9px serif;width:100%;text-align:center;color:#333\"><span class=\"pageNumber\"></span></div>'});await b.close()})()"; open('jl/tmp/pp.js','w').write(js); O=os.path.abspath(R); subprocess.run(['node','jl/tmp/pp.js',O+'/p.html',O+'/Jallo_Restoration_Proposal.pdf'],check=True)

from docx import Document; from docx.shared import Pt,Mm,RGBColor; from docx.oxml.ns import qn; from docx.oxml import OxmlElement; from docx.enum.text import WD_BREAK
D=O+'/Jallo_Restoration_Proposal.docx'; subprocess.run(['pandoc','-f',X,'-t','docx','--resource-path',R,'-o',D,R+'all.md'],check=True); d=Document(D)
for q in d.sections: q.page_width,q.page_height=Mm(210),Mm(297); q.left_margin=q.right_margin=Mm(23); q.top_margin=q.bottom_margin=Mm(23)
for st in d.styles:
    if st.type in(1,2) and hasattr(st,'font'):
        st.font.name='Cambria'; e=st.element.get_or_add_rPr(); f_=e.find(qn('w:rFonts')); [f_.set(qn('w:'+k),'Cambria') for k in('ascii','hAnsi','cs','eastAsia')]; [f_.attrib.pop(qn('w:'+k),None) for k in('asciiTheme','hAnsiTheme','cstheme','eastAsiaTheme')]
        if st.name.lower().startswith('heading') or st.name=='Title': st.font.color.rgb=RGBColor(17,17,17)
for n,z in(('Normal',10.5),('Heading 1',22),('Heading 2',13.5),('Heading 3',11)): next(q for q in d.styles if q.name.lower()==n.lower()).font.size=Pt(z)
W_=Mm(164)
for i in d.inline_shapes:
    k=W_/i.width
    if i.height*k>Mm(205): k=Mm(205)/i.height
    i.height=int(i.height*k); i.width=int(i.width*k)
for q in d.paragraphs:
    if q.style.name.lower()=='heading 1' or q.text.startswith(('Annex A.','Annex B.','Annex C.','Annex D.')) and q.style.name.lower()=='heading 2': q.paragraph_format.page_break_before=True
for q in d.paragraphs:
    if q.style.name.lower()=='heading 1': break
    q.paragraph_format.space_before=Pt(0); q.paragraph_format.space_after=Pt(6)
    for u in q.runs: u.font.size=Pt(10)
for q in d.paragraphs:
    if q.text.startswith('Table '): q.paragraph_format.keep_with_next=True
for t in d.tables:
    w=t._tbl.tblPr.find(qn('w:tblW')); w=w if w is not None else OxmlElement('w:tblW'); w.set(qn('w:type'),'pct'); w.set(qn('w:w'),'5000')
    if w.getparent() is None: t._tbl.tblPr.append(w)
    n=len(t.columns); X0=[c.text for c in t.rows[0].cells]; F_=[.55,.15,.15,.15] if X0[0]=='Item' and X0[1]=='Low' else [.5,.25,.25] if X0[0]=='Cover' else None
    if F_:
        for j,gc in enumerate(t._tbl.tblGrid.findall(qn('w:gridCol'))): gc.set(qn('w:w'),str(int(9300*F_[j])))
        for row in t.rows:
            for j,c in enumerate(row.cells): c.width=int(W_*F_[j])
    b=OxmlElement('w:tblBorders'); [b.append((lambda e:(e.set(qn('w:val'),'single'),e.set(qn('w:sz'),z),e.set(qn('w:color'),'111111'),e)[-1])(OxmlElement('w:'+k))) for k,z in(('top','8'),('bottom','8'))]; t._tbl.tblPr.append(b)
    for j,row in enumerate(t.rows):
        for c in row.cells:
            for q in c.paragraphs:
                q.paragraph_format.space_after=Pt(1); q.paragraph_format.space_before=Pt(1)
                for u in q.runs: u.font.size=Pt(9); u.font.bold=True if j==0 else u.font.bold
d.core_properties.author=''; d.core_properties.title='Restoring Jallo Forest and Rakh Tehra'; d.save(D)
