import re,subprocess,os
import sys
D,H,PDF,TI=sys.argv[1:5]
A=open(D).read()
W='delve underscore showcas pivotal crucial tapestry landscape vibrant robust leverage seamless foster intricate nuanced transformative beacon unlock harness holistic moreover furthermore additionally notably ultimately navigat reimagin serves+as stands+as isn.t+just not+just not+only not+merely more+than+just worth+noting honestly'.split()
print('words',len(A.split()),'flagged',[w for w in W if re.search(w.replace('+',' '),A,re.I)],'dashes',re.findall('.{20}[—–].{20}',A))
b=subprocess.run(['pandoc','-f','gfm','-t','html'],input=A,capture_output=True,text=True,check=True).stdout
css="@page{size:A4;margin:17mm 16mm 18mm}body{font:10pt/1.46 'Inter Display',Inter,sans-serif;color:#22282b;max-width:820px;margin:0 auto;padding:0 12px}h1{font-size:26pt;line-height:1.1;margin:0 0 4px}h2{font-size:15.5pt;margin:24px 0 6px;break-after:avoid}h3{font-size:12pt;margin:16px 0 4px;break-after:avoid}p{margin:0 0 8px}img{width:100%;display:block;margin:10px 0 12px;break-inside:avoid}table{border-collapse:collapse;width:100%;font-size:9pt;margin:8px 0 12px}th{text-align:left;border-bottom:1.4px solid #22282b}td{border-bottom:.6px solid #cfd4d6;vertical-align:top}td,th{padding:4px 8px 4px 0}tr{break-inside:avoid}li{margin:0 0 4px}a{color:#1b5e8f}.t{overflow-x:auto}"
b=b.replace('<table>','<div class="t"><table>').replace('</table>','</table></div>').replace('maps/','images/')
open('r3/pkg/'+H,'w').write(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{TI}</title><style>{css}</style><body>{b}</body></html>')
open('r3/tmp/p.js','w').write("const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);await p.waitForTimeout(800);await p.pdf({path:process.argv[3],preferCSSPageSize:true,printBackground:true,displayHeaderFooter:true,headerTemplate:'<i></i>',footerTemplate:'<div style=\"font-size:8px;width:100%;text-align:center;color:#666\"><span class=pageNumber></span></div>'});await b.close()})()")
r=os.path.abspath('r3/pkg/'); subprocess.run(['node','r3/tmp/p.js',r+'/'+H,r+'/'+PDF],check=True)
