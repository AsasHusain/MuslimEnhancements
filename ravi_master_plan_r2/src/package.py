"""Merge sheets into atlas PDFs with bookmarks, compress satellite backgrounds, write JPG copies."""
import re,pikepdf,io,sys,subprocess,os; from PIL import Image; from concurrent.futures import ProcessPoolExecutor; Image.MAX_IMAGE_PIXELS=None
O='r2/final/'; os.makedirs(O+'maps_jpg',exist_ok=True); os.makedirs('r2/tmp',exist_ok=True)
AT=[f'{i:02d}' for i in range(1,26)]+['25A','25B','25C']+[f'{i:02d}' for i in range(26,33)]
NUM=re.compile(rb'-?\d*\.\d{3,}')
def rnd(m):
    v=float(m[0]); t=(b'%.3f'%v if abs(v)<2 else b'%.2f'%v).rstrip(b'0').rstrip(b'.'); return t if t not in(b'-0',b'') else b'0'
def small(a):
    f,q,mx=a; d=pikepdf.open(f'r2/atlas/{f}.pdf')
    for o in d.objects:
        if isinstance(o,pikepdf.Stream) and o.get('/Subtype')=='/Image' and '/SMask' not in o and o.get('/ColorSpace')=='/DeviceRGB' and o.Width*o.Height>250000:
            im=pikepdf.PdfImage(o).as_pil_image().convert('RGB')
            if max(im.size)>mx: k=mx/max(im.size); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
            b=io.BytesIO(); im.save(b,'JPEG',quality=q); 
            if len(b.getvalue())<len(o.read_raw_bytes()):
                o.write(b.getvalue(),filter=pikepdf.Name.DCTDecode); o.Width,o.Height=im.size; o.BitsPerComponent=8
                if '/DecodeParms' in o: del o['/DecodeParms']
    for p in d.pages: p.contents_coalesce(); p.Contents.write(NUM.sub(rnd,p.Contents.read_bytes()))
    d.save(f'r2/tmp/{f}.pdf',compress_streams=True,object_stream_mode=pikepdf.ObjectStreamMode.generate); subprocess.run(['pdftoppm','-q','-r','150','-jpeg','-jpegopt','quality=80','-singlefile',f'r2/tmp/{f}.pdf',O+'maps_jpg/'+f],check=True)
def title(f):
    t=subprocess.run(['pdftotext','-q','-raw',f'r2/tmp/{f}.pdf','-'],capture_output=True,text=True).stdout.split('\n'); i=next((i for i,l in enumerate(t) if l.startswith('Lahore and Sheikhupura Districts')),None); return t[i+1] if i is not None else f
def merge(fs,labels,out,ttl):
    d=pikepdf.new()
    with d.open_outline() as ol:
        for f,l in zip(fs,labels): p=len(d.pages); d.pages.extend(pikepdf.open(f'r2/tmp/{f}.pdf').pages); ol.root.append(pikepdf.OutlineItem(f'{l}  {title(f)}',p))
    d.docinfo['/Title']=ttl; d.save(O+out,compress_streams=True,object_stream_mode=pikepdf.ObjectStreamMode.generate); print(out,len(d.pages),round(os.path.getsize(O+out)/1e6,1),'MB')
if __name__=='__main__':
    A=['sheet_'+i for i in AT]; C=[f'compare_C{i}' for i in range(1,10)]
    with ProcessPoolExecutor(3) as ex: list(ex.map(small,[(f,76,4000) for f in A+C]+[('A0_master_plan',88,8000)]))
    merge(A,['Sheet '+i for i in AT],'Ravi_R2_Planning_Atlas_A1.pdf','Ravi Master Plan Revision 2: planning atlas'); merge(C,[f'Sheet C{i}' for i in range(1,10)],'Ravi_R2_Comparison_with_RUDA_A1.pdf','Ravi Master Plan Revision 2 compared with the RUDA zoning plan'); merge(['A0_master_plan'],['A0'],'Ravi_R2_Master_Plan_A0.pdf','Ravi Master Plan Revision 2: optimised master plan')
    if 'a3' not in sys.argv: sys.exit()
    from pypdf import PdfWriter
    for a in('Planning_Atlas','Comparison_with_RUDA'):
        w=PdfWriter(clone_from=O+f'Ravi_R2_{a}_A1.pdf')
        for p in w.pages: p.scale_by(.5)
        w.write('r2/tmp/a3.pdf'); pikepdf.open('r2/tmp/a3.pdf').save(O+f'Ravi_R2_{a}_A3.pdf',compress_streams=True,object_stream_mode=pikepdf.ObjectStreamMode.generate); print('A3',a,round(os.path.getsize(O+f'Ravi_R2_{a}_A3.pdf')/1e6,1),'MB')
