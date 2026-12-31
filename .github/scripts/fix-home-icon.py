from PIL import Image, ImageDraw
from pathlib import Path
import io, os, json, re
kind=os.environ["ICON_KIND"]
root=Path(os.environ["ICON_ROOT"])
root.mkdir(exist_ok=True)
out=root/"app-icon.png"
N=1024
if kind=="iaca":
    im=Image.new("RGB",(N,N),"#CAFF58")
    d=ImageDraw.Draw(im)
    # Recreate the existing IACA favicon symbol, scaled proportionally.
    pts1=[(7,28),(15,11),(20,11),(12,28)]
    pts2=[(17,28),(25,11),(28,11),(34,28),(29,28),(26,19),(22,28)]
    for pts in (pts1,pts2):
        d.polygon([(int((x-20)*30+512),int((y-20)*30+512)) for x,y in pts],fill="#121413")
else:
    source=Path(os.environ["ICON_SOURCE"])
    if not source.exists():
        raise FileNotFoundError(source)
    src=Image.open(source).convert("RGBA")
    # Trim uniform background around the mark, without stretching it.
    bg=src.getpixel((0,0))
    import numpy as np
    a=np.array(src)
    delta=np.max(np.abs(a[:,:,:3].astype("int16")-np.array(bg[:3],dtype="int16")),axis=2)
    mask=(a[:,:,3]>25)&(delta>35)
    ys,xs=np.where(mask)
    if len(xs)>50:
        left,right,top,bottom=int(xs.min()),int(xs.max()+1),int(ys.min()),int(ys.max()+1)
        pad=max(4,int(max(right-left,bottom-top)*.04))
        src=src.crop((max(0,left-pad),max(0,top-pad),min(src.width,right+pad),min(src.height,bottom+pad)))
    bgcolor="#180d12" if kind=="orvie" else "#142D90"
    im=Image.new("RGBA",(N,N),bgcolor)
    src.thumbnail((860,860),Image.Resampling.LANCZOS)
    im.alpha_composite(src,((N-src.width)//2,(N-src.height)//2))
im.save(out,optimize=True)
manifest=root/"manifest.webmanifest"
m=json.loads(manifest.read_text())
m["icons"]=[{"src":"/app-icon.png","sizes":"1024x1024","type":"image/png","purpose":"any"}]
manifest.write_text(json.dumps(m,indent=2)+"\\n")
page=Path(os.environ["ICON_PAGE"])
txt=page.read_text()
if kind=="orvie":
    txt=txt.replace('apple:"/orvie-logo-hq.png"','apple:"/app-icon.png"')
else:
    txt=re.sub(r'(<link rel="apple-touch-icon" href=")[^"]+(")',r'\\g<1>/app-icon.png\\2',txt)
page.write_text(txt)
print("Created",out)
