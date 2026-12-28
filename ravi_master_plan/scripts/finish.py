"""Recompress sheet images: JPEG inside the vector PDF, 256-colour PNG."""
import numpy as np,sys,io,pikepdf,os
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
import re
HEX=sorted(set(re.findall(r"#[0-9a-f]{6}",open('src/carto.py').read()+open('src/sheets.py').read())))[:150]
def pal(im):
    # keep every map colour exactly; share the remaining slots among the image tones
    fix=[tuple(int(h[i:i+2],16) for i in(1,3,5)) for h in HEX]+[(255,255,255),(0,0,0)]; q=im.resize((im.width//3,im.height//3)).quantize(256-len(fix),method=Image.Quantize.MEDIANCUT); p=q.getpalette()[:3*(256-len(fix))]; P=Image.new('P',(1,1)); P.putpalette((p+[c for r in fix for c in r]+[0]*768)[:768]); o=np.asarray(im.quantize(palette=P,dither=Image.Dither.NONE)).copy(); src=np.asarray(im); full=(p+[c for r in fix for c in r]); w=[i for i in range(len(full)//3) if full[3*i:3*i+3]==[255,255,255]][0]; o[(src==255).all(2)]=w; O=Image.fromarray(o,'P'); O.putpalette(full); return O
for a in sys.argv[1:]:
    p=pikepdf.open(f'out/{a}.pdf')
    for ob in p.objects:
        if isinstance(ob,pikepdf.Stream) and ob.get('/Subtype')=='/Image' and ob.get('/ColorSpace')=='/DeviceRGB' and int(ob.Width)*int(ob.Height)>250000 and '/SMask' not in ob:
            im=pikepdf.PdfImage(ob).as_pil_image().convert('RGB'); b=io.BytesIO(); im.save(b,'JPEG',quality=84); ob.write(b.getvalue(),filter=pikepdf.Name.DCTDecode); 
            for k in('/DecodeParms','/Predictor'): 
                if k in ob: del ob[k]
    os.makedirs('final/sheets',exist_ok=True); os.makedirs('final/png',exist_ok=True); p.save(f'final/sheets/{a}.pdf',compress_streams=True); im=Image.open(f'out/{a}.png').convert('RGB'); pal(im).save(f'final/png/{a}.png',optimize=True); print(a,os.path.getsize(f'final/sheets/{a}.pdf')>>20,'MB pdf',os.path.getsize(f'final/png/{a}.png')>>20,'MB png')
