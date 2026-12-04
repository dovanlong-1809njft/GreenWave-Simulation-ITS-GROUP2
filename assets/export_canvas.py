"""Xuất PNG trực tiếp từ hàm Canvas trong HTML; không chạy mã mô phỏng JS.
Chạy: python assets/export_canvas.py DUONG_DAN_HTML --edge DUONG_DAN_MSEDGE
"""
import argparse,base64,hashlib,html,json,math,re,subprocess,tempfile
from pathlib import Path

def extract(source,name):
    start=source.index("function "+name+"(")
    opening=source.index("{",start)
    depth=1; end=opening+1
    while depth:
        if source[end]=="{":depth+=1
        elif source[end]=="}":depth-=1
        end+=1
    return source[start:end]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("--edge",default=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
    args=parser.parse_args()
    source=args.source.read_text(encoding="utf-8")
    names=["drawBrakeLights","drawSedan","drawSuv","drawMiniBus","drawMotorbike"]
    drawing="\n".join(extract(source,name) for name in names)
    # Chỉ các hàm hình học ở trên được đưa vào trang xuất; không có script bên ngoài.
    script=drawing+"\n"+r'''
    const output=[];
    const specs=[['sedan','drawSedan',18,9.6,'#2563EB'],['suv','drawSuv',21,11,'#0D9488'],['mini_bus','drawMiniBus',26,11.6,'#EAB308'],['motorcycle','drawMotorbike',12,8,'#DC2626']];
    for(const [kind,fn,w,h,color] of specs){
      for(const braking of [false,true]){
        const scale=16, canvas=document.createElement('canvas');
        canvas.width=Math.ceil(w+8)*scale; canvas.height=Math.ceil(h+8)*scale;
        const ctx=canvas.getContext('2d');ctx.scale(scale,scale);
        const x=w+4,y=canvas.height/scale/2;
        if(kind==='motorcycle')drawMotorbike(ctx,x,y,color,'#F8FAFC',braking);
        else window[fn](ctx,x,y,color,braking);
        output.push({name:kind+(braking?'_brake':'')+'.png',width:canvas.width,height:canvas.height,front_px:x*scale,center_y_px:y*scale,data:canvas.toDataURL('image/png')});
      }
    }
    for(const phase of ['red','yellow','green']){
      const canvas=document.createElement('canvas'),scale=8;canvas.width=66*scale;canvas.height=26*scale;
      const ctx=canvas.getContext('2d');ctx.scale(scale,scale);
      ctx.fillStyle='#1F2937';ctx.fillRect(2,2,62,22);ctx.strokeStyle='#111827';ctx.lineWidth=1;ctx.strokeRect(2,2,62,22);
      ['red','yellow','green'].forEach((key,i)=>{ctx.beginPath();ctx.arc(14+19*i,13,5.5,0,Math.PI*2);ctx.fillStyle=key===phase?{red:'#EF4444',yellow:'#F59E0B',green:'#22C55E'}[key]:'#4B5563';ctx.fill();});
      output.push({name:'signal_'+phase+'.png',width:canvas.width,height:canvas.height,data:canvas.toDataURL('image/png')});
    }
    document.body.textContent=JSON.stringify(output);
    '''
    target=Path(__file__).resolve().parent
    # Edge profile riêng trong vùng tạm; không động tới profile trình duyệt người dùng.
    temp=Path(tempfile.mkdtemp(prefix="green_wave_canvas_"))
    page=temp/"export.html";page.write_text("<!doctype html><meta charset='utf-8'><body><script>"+script+"</script>",encoding="utf-8")
    result=subprocess.run([args.edge,"--headless=new","--disable-gpu","--no-first-run","--disable-extensions","--disable-background-networking","--user-data-dir="+str(temp/"profile"),"--dump-dom",page.as_uri()],capture_output=True,timeout=60,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    dom=result.stdout.decode("utf-8",errors="replace")
    match=re.search(r"<body>(.*?)</body>",dom,re.S)
    if not match:raise RuntimeError("Không đọc được Canvas export: "+result.stderr.decode(errors="replace")[-1000:])
    output=json.loads(html.unescape(match.group(1)))
    for item in output:
        (target/item["name"]).write_bytes(base64.b64decode(item.pop("data").split(",",1)[1]))
    manifest={"source_sha256":hashlib.sha256(args.source.read_bytes()).hexdigest(),"method":"Canvas.toDataURL; drawing functions only; vehicle scale16; signal scale8; transparent canvas", "assets":output}
    (target/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    for item in output:print(item["name"],item["width"],item["height"])

if __name__=="__main__":main()
