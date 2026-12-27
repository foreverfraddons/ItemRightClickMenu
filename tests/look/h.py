# the test bench: a login of a character = a fresh client with the same saved file. S.png() draws what's on screen.
import lupa.lua51 as lupa, json, re, math, os
import cairocffi as cairo
from PIL import Image, ImageFont
SRC='/home/claude/src/AltOrders'
FP='/usr/share/fonts/truetype/google-fonts/ofl/overpass/Overpass[wght].ttf'
if not os.path.exists(FP): FP='/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf'
if not os.path.exists(FP): FP='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf'
_f={}
def font(sz):
    k=max(1,round(sz*4)/4)
    if k not in _f: _f[k]=ImageFont.truetype(FP,k)
    return _f[k]
TOK=re.compile(r'\|c[0-9a-fA-F]{8}|\|r|\|T.*?\|t|\n')
def runs(s,col):
    out=[];p=0;stack=[col]
    for m in TOK.finditer(s):
        if m.start()>p: out.append(('t',s[p:m.start()],stack[-1]))
        t=m.group()
        if t=='\n': out.append(('n','',col))
        elif t.startswith('|c'): stack.append(tuple(int(t[i:i+2],16)/255 for i in(4,6,8)))
        elif t=='|r' and len(stack)>1: stack.pop()
        p=m.end()
    if p<len(s): out.append(('t',s[p:],stack[-1]))
    return out
def layout(s,size,width,col=(1,1,1)):
    f=font(size); L=[[]]; x=0
    for k,t,c in runs(s,col):
        if k=='n': L.append([]); x=0; continue
        for w in re.findall(r'\s+|\S+',t):
            n=f.getlength(w)
            if width and x+n>width+.5 and x>0 and not w.isspace(): L.append([]); x=0
            L[-1].append((w,c,x,n)); x+=n
    return L
def measure(s,size,width,b=False):
    L=layout(str(s),size,width); return max([(l[-1][2]+l[-1][3]) if l else 0 for l in L]+[0]),len(L)
class Sim:
    def __init__(s,cc=False):
        s.lua=lupa.LuaRuntime(unpack_returned_tuples=True,encoding='latin-1'); G=s.lua.globals()
        m=json.load(open('/home/claude/dev/methods.json'))
        G.METHODS=s.lua.table_from({k:s.lua.table_from({x:True for x in v}) for k,v in m.items()}); G.MEASURE=measure
        s.lua.execute(open('/home/claude/dev/client.lua').read())
        for f in ['','_2','_3','_4','_5','_6']: s.lua.execute(open(f'{__import__("os").environ.get("FDB","/home/claude/fdb")}/ForeverDB/ForeverDB{f}.lua',encoding='latin-1').read())
        s.lua.execute(open('/home/claude/dev/world.lua').read()); s.cache={}
        s.x('''function ser(v) if type(v)=="table" then local o={} for k,x in pairs(v) do o[#o+1]="["..ser(k).."]="..ser(x) end return "{"..table.concat(o,",").."}" elseif type(v)=="string" then return ("%q"):format(v) else assert(type(v)=="number" or type(v)=="boolean", "can't save a "..type(v)) return tostring(v) end end''')
    def x(s,c): return s.lua.execute(c)
    def e(s,c): return s.lua.eval(c)
    suite=[]
    def login(s,name,wait=5):
        errs=s.errors(); assert not errs, errs
        s.x('if AltOrders then T.fire("PLAYER_LOGOUT") SAVED = ser(AltOrdersDB) end AltOrders=nil AltOrdersDB = SAVED and assert(loadstring("return "..SAVED))() W.boot()')
        s.x('UISpecialFrames, SlashCmdList = {}, {} UIParent=nil UIParent=CreateFrame("Frame","UIParent"); UIParent.__w,UIParent.__h=1600,900; Minimap=CreateFrame("Minimap","Minimap",UIParent); Minimap:SetSize(140,140); Minimap:SetPoint("TOPRIGHT",-20,-20)')
        s.x(f'W.me=W.chars["{name}"]')
        s.x('if W.windows then W.windows() end')
        for a,d in s.suite: s.addon(a,d)
        ld=s.lua.eval('function(src,n) local f,e=loadstring(src,"@"..n) if not f then error(e) end f("AltOrders",{}) end')
        for l in open(SRC+'/AltOrders.toc').read().splitlines():
            if l and not l.startswith('#'): ld(open(f'{SRC}/{l}').read(),l)
        for a,d in s.suite: s.x(f'T.fire("ADDON_LOADED","{a}")')
        s.x('T.fire("ADDON_LOADED","AltOrders") T.fire("PLAYER_LOGIN") T.fire("PLAYER_ENTERING_WORLD")'); s.step(wait)
    def addon(s,a,d):
        import glob
        f=s.lua.eval('function(src,n,a) local f,e=loadstring(src,"@"..n) if not f then error(e) end NSX=NSX or {} NSX[a]=NSX[a] or {} local ok,er=pcall(f,a,NSX[a]) if not ok then T.sideerr=T.sideerr or {} T.sideerr[#T.sideerr+1]=a.."/"..n..": "..tostring(er) end end')
        s.x(f'NSX=NSX or {{}} NSX["{a}"]=nil')
        for l in open(f'{d}/{a}.toc',encoding='utf-8-sig').read().splitlines():
            l=l.strip().replace('\\\\','/').replace('\\','/')
            if l and not l.startswith('#') and l.endswith('.lua') and not l.startswith('WorldMap'): f(open(f'{d}/{l}',encoding='latin-1').read(),l,a)
    def step(s,n): s.x(f'T.step({n})')
    def errors(s): return list(s.G('T.errors').values())
    def G(s,n): return s.lua.eval(n)
    def png(s,path,frame,scale=1.0,pad=12):
        fr=s.lua.eval(frame); ops=[]; T=s.G('T'); T.draw(lambda *a:ops.append(a),fr)
        l,b,w,h=T.rect(fr); k=fr.GetEffectiveScale(fr); l,b,w,h=l*k-pad,b*k-pad,w*k+2*pad,h*k+2*pad
        S=cairo.ImageSurface(cairo.FORMAT_ARGB32,int(w*scale),int(h*scale)); c=cairo.Context(S); c.scale(scale,scale); c.set_source_rgb(.2,.23,.22); c.paint()
        X=lambda x:x-l; Y=lambda y:h-(y-b)
        face=cairo.ToyFontFace(os.path.basename(FP).split('[')[0].split('.')[0].replace('OpenSans','Open Sans').replace('DejaVuSansCondensed','DejaVu Sans Condensed'))
        for o in ops:
            cl=list(o[5].values()); c.save(); c.rectangle(X(cl[0]),Y(cl[1]+cl[3]),cl[2],cl[3]); c.clip()
            if o[0]=='tex':
                _,x,y,tw,th,_,a,col,tex,rot,tc,gr=(list(o)+[None]*3)[:12]; q=(list(col.values())+[1])[:4]
                if tw>0 and th>0: s.tex(c,tex,X(x),Y(y+th),tw,th,q,a,list(tc.values()) if tc else None,list(gr.values()) if gr else None)
            elif o[0]=='text':
                _,x,y,tw,th,_,a,col,txt,size,jh,jv,nw,sp=o[:14]; q=tuple(col.values())
                L=layout(txt,size,0 if nw else tw,q); lh=size*1.17+sp; tot=lh*len(L)-sp; y0=Y(y+th)+(0 if jv=='TOP' else (th-tot)/2)
                if nw: c.rectangle(X(x)-1,Y(y+th)-4,tw+2,th+8); c.clip()
                for i,ln in enumerate(L):
                    lw=(ln[-1][2]+ln[-1][3]) if ln else 0; x0=X(x)+(0 if jh=='LEFT' else tw-lw if jh=='RIGHT' else (tw-lw)/2)
                    for t,cc,dx,ww in ln: c.set_font_face(face); c.set_font_size(size); c.set_source_rgba(*cc[:3],a); c.move_to(x0+dx,y0+i*lh+size*.93); c.show_text(t)
            c.restore()
        S.write_to_png(path)
    def tex(s,c,tex,x,y,w,h,q,a,tc,gr):
        m=re.search(r'AltOrders\\Media\\(\w+)',tex)
        if tex=='' or 'WHITE8' in tex.upper():
            if gr: g=cairo.LinearGradient(0,y+h,0,y); g.add_color_stop_rgba(0,*gr[:3],a); g.add_color_stop_rgba(1,*gr[3:],a); c.set_source(g)
            else: c.set_source_rgba(*q[:3],a*q[3])
            c.rectangle(x,y,w,h); c.fill(); return
        if not m:
            hsh=hash(tex)%360/360; import colorsys; r=colorsys.hsv_to_rgb(hsh,.45,.6); c.set_source_rgba(*r,a); c.rectangle(x,y,w,h); c.fill(); return
        n=m.group(1)
        if n not in s.cache: s.cache[n]=Image.open(f'{SRC}/Media/{n}.tga').convert('RGBA')
        im=s.cache[n]; W,H=im.size; tc=tc or [0,1,0,1]; fx,fy=tc[0]>tc[1],tc[2]>tc[3]
        u0,u1=sorted(tc[:2]); v0,v1=sorted(tc[2:]); cr=im.crop((round(u0*W),round(v0*H),max(round(u0*W)+1,round(u1*W)),max(round(v0*H)+1,round(v1*H))))
        if fx: cr=cr.transpose(0)
        if fy: cr=cr.transpose(1)
        r,g,b,al=cr.split(); r=r.point(lambda v:int(v*q[0])); g=g.point(lambda v:int(v*q[1])); b=b.point(lambda v:int(v*q[2]))
        pm=Image.merge('RGBA',(b,g,r,al)).convert('RGBa'); buf=bytearray(pm.tobytes()); S=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_ARGB32,cr.width,cr.height)
        c.save(); c.translate(x,y); c.scale(w/cr.width,h/cr.height); c.set_source_surface(S,0,0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint_with_alpha(min(1,a*q[3])); c.restore()
