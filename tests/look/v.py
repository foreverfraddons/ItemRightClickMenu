# the look, in the simulated client of AltOrders' dev kit. Q_REPO = a clone of foreverfraddons/Questicus. t.py = checks, run.py = pictures
import sys,re,json,os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from h import *
R=D+'/../../ItemRightClickMenu'; Q=os.environ.get('Q_REPO','/home/claude/foreverfraddons/questicus')+'/Questicus'
class V(Sim):
    def __init__(s):
        s.lua=lupa.LuaRuntime(unpack_returned_tuples=True,encoding='latin-1'); G=s.lua.globals()
        m=json.load(open(D+'/methods.json'))
        G.METHODS=s.lua.table_from({k:s.lua.table_from({x:True for x in v}) for k,v in m.items()}); G.MEASURE=measure
        c=open(D+'/client.lua').read()
        c=c.replace('DIALOG = 5 }','DIALOG = 5, FULLSCREEN = 6, FULLSCREEN_DIALOG = 7, TOOLTIP = 8 }',1).replace('DIALOG = 5, TOOLTIP = 6 }','DIALOG = 5, FULLSCREEN = 6, FULLSCREEN_DIALOG = 7, TOOLTIP = 8 }')
        c=c.replace('__font','__fsz').replace('__tc4','__UV').replace('__raw','__zraw'); c=c.replace('KIND.StatusBar =','KIND.Slider = ext("Frame", "SimpleSliderAPI"); KIND.StatusBar =',1).replace('-- text size (python measures)','function X:SetThumbTexture(t) self.__th=self:CreateTexture(nil,"OVERLAY"); self.__th:SetTexture(t) end function X:GetThumbTexture() return self.__th end local sv0=X.SetValue function X:SetValue(v) sv0(self,v); if self.__th then self.__th.__pts={}; self.__th:SetPoint("CENTER",self,"LEFT",11+(self:GetWidth()-22)*v/(self.__max or 1),0) end fire(self,"OnValueChanged",v) end'); s.lua.execute(c); s.cache={}
        s.x(open(D+'/w.lua').read())
    def load(s,d,name,files,ns):
        ld=s.lua.eval('function(src,n,a,ns) local f,e=loadstring(src,"@"..n) if not f then error(e) end f(a,ns) end')
        for f in files: ld(open(f'{d}/{f}').read(),f,name,ns)
    def questicus(s,look='nil'):
        s.x('''Questicus={name="Questicus",MEDIA="Interface\\\\AddOns\\\\Questicus\\\\Media\\\\",db={look=%s},ready=true,L=setmetatable({},{__index=function(_,k) return k end}),On=function() end,Send=function() end,Secret=function() return false end}'''%look)
        s.load(Q,'Questicus',['Theme.lua'],s.lua.table()); s.x('Questicus.T.Apply()')
    def addon(s):
        s.ns=s.lua.table(); s.load(R,'ItemRightClickMenu',[l for l in open(R+'/ItemRightClickMenu.toc').read().splitlines() if l.endswith('.lua')],s.ns); s.lua.globals().NS=s.ns
        s.x('T.fire("ADDON_LOADED","ItemRightClickMenu") T.fire("PLAYER_LOGIN")'); s.step(1)
    def tex(s,c,tex,x,y,w,hh,q,a,tc,gr):
        m=re.search(r'AddOns\\(ItemRightClickMenu|Questicus)\\Media\\(.+)$',tex)
        if m:
            n=m.group(2).replace('\\','/'); p=(R if m.group(1)[0]=='I' else Q)+'/Media/'+n+'.tga'
            if n not in s.cache: s.cache[n]=Image.open(p).convert('RGBA')
            tex='AltOrders\\Media\\'+'K'+str(abs(hash(n))); s.cache['K'+str(abs(hash(n)))]=s.cache[n]
        return Sim.tex(s,c,tex,x,y,w,hh,q,a,tc,gr)
    def chk(s):
        e=s.errors(); assert not e,e[:3]
