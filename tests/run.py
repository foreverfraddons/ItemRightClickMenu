import lupa.lua51 as L, sys, re, pathlib
import os
T=pathlib.Path(__file__).resolve().parent; R=T.parent/'ItemRightClickMenu'   # needs: pip install lupa
# a clone of foreverfraddons/CommandCenter, for the tests inside Command Center (left out without it)
CCD=pathlib.Path(os.environ.get('CC_REPO', '/nowhere'))/'CommandCenter'
def new():
    l=L.LuaRuntime(unpack_returned_tuples=True); l.execute(open(T/'mock.lua').read()); return l
def load(l,p,name,ns):
    f=l.eval('function(s,n) local f,e=loadstring(s,"@"..n); assert(f,e); return f end')(p.read_text(),p.name); f(name,ns)
def addon(l,name='ItemRightClickMenu'):
    ns=l.table()
    for x in (R/'ItemRightClickMenu.toc').read_text().splitlines():
        if x.endswith('.lua'): load(l,R/x,name,ns)
    return ns
SUITE=r'''
return function(S, solo, UI)
  local n=0
  local function ok(c,m) n=n+1; if not c then error("FAIL "..m,2) end end
  local menu
  local real=UI.Menu; UI.Menu=function(u,a,items) menu=items; return real(u,a,items) end
  local function item(p) for _,i in ipairs(menu or {}) do if i.text:find(p,1,true) then return i end end end
  -- plain click does nothing; Alt does
  click(100,0,1); ok(not menu,"no key = no menu")
  ALT=true; click(100,0,1); ok(menu and item("Open") and item("Link it") and item("Copy name") and item("Wowhead") and item("Where it") and item("Mark as") and item("Delete multiple"),"bag menu")
  ok(not item("Preview"),"clam not dressable")
  -- open all
  item("Open").func(); ok(CC_OpenAllButton:IsShown() and CC_OpenAllButton.attrs.item=="0 1" and CC_OpenAllButton.tmpl:find("Secure"),"open all")
  BAGS[0][1].hasLoot=nil; fire("LOOT_OPENED"); fire("LOOT_CLOSED"); flush(); ok(not CC_OpenAllButton:IsShown(),"open all ends"); BAGS[0][1].hasLoot=true
  -- a fight during Open all (the game hides it just before the lockdown)
  click(100,0,1); item("Open").func(); fire("PLAYER_REGEN_DISABLED"); COMBAT=true; ok(not CC_OpenAllButton:IsShown(),"open all hidden in combat"); fire("BAG_UPDATE_DELAYED"); flush(); COMBAT=false; fire("PLAYER_REGEN_ENABLED"); flush(); ok(CC_OpenAllButton:IsShown(),"open all back"); CC_OpenAllButton:Hide()
  BAGS[0][1].hasLoot=nil; fire("BAG_UPDATE_DELAYED"); flush(); BAGS[0][1].hasLoot=true
  click(200,0,2); item("Preview").func(); ok(DRESS==LINK(200),"preview")
  CHATBOX.inserted=nil; item("Link it").func(); flush(); ok(CHATBOX.inserted==LINK(200),"link")
  -- newer client: only ChatFrameUtil, and no chat box open yet
  local ga,il=ChatEdit_GetActiveWindow,ChatEdit_InsertLink; ChatEdit_GetActiveWindow,ChatEdit_InsertLink=nil,nil; local opened
  ChatFrameUtil={GetActiveWindow=function() return opened end,OpenChat=function() opened=CHATBOX end,InsertLink=function(l) CHATBOX.inserted=l end}
  CHATBOX.inserted=nil; S.ItemMenuChatLink("A"); flush(); ok(CHATBOX.inserted=="A","util open"); S.ItemMenuChatLink("B"); ok(CHATBOX.inserted=="B","util insert")
  ChatFrameUtil=nil; ChatEdit_GetActiveWindow,ChatEdit_InsertLink=ga,il
  item("Copy name").func(); item("Wowhead").func()
  -- where it comes from + every row's detail
  click(100,0,1); item("Where it").func(); flush(); ok(CC_ItemSource:IsShown(),"source"); ok(LOADED=="ForeverDB","loads ForeverDB")
  local rows=0; for _,f in ipairs(FRAMES) do if f.data and f.kind=="Button" and f.shown and f.data.kind then rows=rows+1; S.ItemMenuShowDetail(f.data) end end
  ok(rows==8,"8 source rows, got "..rows)
  ok(S.ItemMenuPin("m1411",50,51,"x") and PIN[1]==1411,"pin")
  -- extras
  local seen; table.insert(S.ItemMenuExtras or (function() S.ItemMenuExtras={} return S.ItemMenuExtras end)(),function(add,id,_,b,s) seen={id,b,s}; add({text="EXTRA"}) end)
  click(100,0,1); ok(item("EXTRA") and seen[1]==100 and seen[2]==0 and seen[3]==1,"extras")
  -- chat link
  menu=nil; click(100); ok(menu and not item("Delete") and not item("Mark as") and not item("Open all"),"chat menu")
  menu=nil; NOW=NOW+1; SetItemRef("item:100::",LINK(100),"RightButton"); flush(); ok(menu,"SetItemRef")
  -- delete queue: one per click
  local D=DressUpFrame
  CTRL=true; click(300,0,3,"LeftButton"); ok(PREVIEWED and not D:IsShown(),"no preview when queueing"); SIDE=true; click(300,0,4,"LeftButton"); SIDE=nil; ok(not SideDressUpFrame:IsShown(),"nor in the small one")
  click(200,0,2,"LeftButton"); ok(not D:IsShown() and S.ItemMenuIsQueued(0,2),"weapon queued, no preview"); click(200,0,2,"LeftButton"); ok(not D:IsShown() and not S.ItemMenuIsQueued(0,2),"nor when taking it out")
  ALT=false; click(200,0,2,"LeftButton"); ok(D:IsShown(),"plain Ctrl+click still previews"); ALT=true; click(200,0,2,"LeftButton"); ok(D:IsShown(),"one already open stays"); click(200,0,2,"LeftButton"); D:Hide()
  COMBAT=true; click(200,0,2,"LeftButton"); ok(D:IsShown(),"left alone in a fight"); COMBAT=false; D:Hide(); CTRL=false
  ok(CC_UnwantedButton:IsShown() and S.ItemMenuIsQueued(0,3) and S.ItemMenuIsQueued(0,4),"queued")
  CC_UnwantedButton.scripts.OnClick(CC_UnwantedButton,"LeftButton"); flush(); ok(not BAGS[0][3] and BAGS[0][4],"one delete per click")
  CC_UnwantedButton.scripts.OnClick(CC_UnwantedButton,"RightButton"); flush(); ok(not S.ItemMenuIsQueued(0,4) and BAGS[0][4],"clear queue")
  -- unwanted
  click(300,0,4); item("Mark as").func(); flush()
  local conf=_G.ItemRightClickMenu_Confirm; ok(conf and conf:IsShown(),"confirm window")
  S.ItemMenuSetUnwanted(300,true); S.ItemMenuSweep(true); ok(CC_UnwantedButton:IsShown(),"unwanted button")
  fire("PLAYER_REGEN_DISABLED"); COMBAT=true; ok(not CC_UnwantedButton:IsShown(),"hidden in combat"); BAGS[0][4].stackCount=1; fire("BAG_UPDATE_DELAYED"); flush(); ok(not CC_UnwantedButton:IsShown(),"stays hidden")
  COMBAT=false; fire("PLAYER_REGEN_ENABLED"); flush(); ok(CC_UnwantedButton:IsShown(),"back after combat")
  CC_UnwantedButton.scripts.OnClick(CC_UnwantedButton,"LeftButton"); flush(); ok(not BAGS[0][4],"unwanted deleted")
  -- settings
  S:ShowItemMenu(); ok(CC_ItemMenu:IsShown(),"settings"); S:RefreshItemMenu()
  local info; for _,f in ipairs(FRAMES) do if f.kind=="FontString" and type(f.text_)=="string" and (f.text_:find("uses ForeverDB, build") or f.text_:find("Recorded:")) then info=f.text_ end end
  ok(info and (solo and info:find("uses ForeverDB")) or info:find("Recorded:"),"db line: "..tostring(info)); S:HideItemMenu()
  -- none / left / off
  local c=S.ItemMenuCfg(); ALT=false; c.mod="none"; menu=nil; BTN="RightButton"; NOW=NOW+1; C_Container.UseContainerItem(0,1); flush(); ok(menu,"no-key mode")
  c.mod="alt"; c.button="left"; ALT=true; menu=nil; click(100,0,1); ok(not menu,"right ignored"); click(100,0,1,"LeftButton"); ok(menu,"left works"); c.button="right"
  c.on=false; menu=nil; click(100,0,1); ok(not menu,"off"); c.on=true; ALT=false
  -- disenchant / pick lock
  ALT=true
  local keep=BAGS[0]; local axe,axe2={itemID=500,stackCount=1,quality=2},{itemID=500,stackCount=1,quality=2}
  local function reset() axe={itemID=500,stackCount=1}; BAGS[0]={axe,{itemID=400,stackCount=1,hasLoot=true,locked=true},{itemID=501,stackCount=1},{itemID=502,stackCount=1}} end reset()
  local function has(id,sl,t) menu=nil; click(id,0,sl); return item(t) end
  ok(not has(500,1,"Disenchant") and not has(400,2,"Pick lock") and not item("Open"),"not an enchanter / rogue; no Open on a locked box")
  PROF=333; ok(has(500,1,"Disenchant"),"by profession"); PROF=171; ok(not has(500,1,"Disenchant"),"alchemist"); PROF=nil
  KNOWN[13262]=true; ok(has(500,1,"Disenchant") and not item("Pick"),"enchanter"); ok(not has(501,3,"Disenchant"),"tabard"); ok(not has(502,4,"Disenchant"),"not disenchantable")
  BAGS[0][3]={itemID=503,stackCount=1}; ok(not has(503,3,"Disenchant"),"white"); BAGS[7]={{itemID=500,stackCount=1}}; menu=nil; click(500,7,1); ok(menu and not item("Disenchant"),"bank bag")
  menu=nil; click(500); ok(menu and not item("Disenchant"),"chat link")
  -- one click on the line is the cast: no second button anywhere
  has(500,1,"Disenchant"); local B=CC_ItemSpellLine; local row=B.over
  ok(B:IsShown() and B.strata=="TOOLTIP" and B.tmpl:find("Secure") and row and row.text.text_=="Disenchant" and B:GetFrameLevel()>row:GetFrameLevel() and B.parent==UIParent,"lies over the Disenchant line")
  local MENU=row.parent; ok(MENU:IsShown() and not CC_ItemSpellButton,"menu open, no pop-up")
  local c1=secureClick(B); ok(c1 and c1[1]==13262 and c1[2]==axe,"the click casts on the item"); ok(not B:IsShown() and not MENU:IsShown() and not B.attrs.type and not B.attrs["target-slot"] and not B.over,"menu closed, button disarmed")
  -- swapped for an identical item, or sorted away: never cast
  reset(); has(500,1,"Disenchant"); BAGS[0][1]={itemID=500,stackCount=1}; ok(not secureClick(B) and not B:IsShown() and not MENU:IsShown(),"identical item swapped in: no cast")
  reset(); has(500,1,"Disenchant"); BAGS[0][1]=nil; ok(not secureClick(B) and not B:IsShown(),"item gone: no cast")
  -- closed, or another menu with the same lines: gone
  reset(); has(500,1,"Disenchant"); UI:CloseMenu(); ok(not B:IsShown() and not secureClick(B),"closing the menu takes it away")
  has(500,1,"Disenchant"); UI:Menu(nil,{{text="a"},{text="b"},{text="c"}}); ok(MENU:IsShown() and not B:IsShown() and not B.attrs.type,"another menu: gone")
  has(500,1,"Disenchant"); has(503,3,"Copy"); ok(not B:IsShown(),"menu of another item: gone")
  -- review 2026-12-22: double-click, two buttons, swapped between click and menu
  reset(); has(500,1,"Disenchant"); ok(secureClick(B,true)[2]==axe,"opened with the right button: a fast click casts")
  S.ItemMenuCfg().button="left"; menu=nil; click(500,0,1,"LeftButton"); NOW=NOW-1; ok(not secureClick(B,true) and B:IsShown() and MENU:IsShown(),"opened with the left button: a double-click doesn't cast"); menu=nil; click(500,0,1,"LeftButton"); NOW=NOW-1; ok(not secureClick(B,true,0.6) and B:IsShown(),"nor one held down for long"); ok(secureClick(B)[2]==axe,"a click after that does"); S.ItemMenuCfg().button="either"; click(500,0,1,"RightButton"); NOW=NOW-1; ok(secureClick(B,true),"either button, opened with the right: a fast click casts"); S.ItemMenuCfg().button="right"
  reset(); menu=nil; BTN="RightButton"; NOW=NOW+1; HandleModifiedItemClick(LINK(500),{IsBagAndSlot=function() return true end,GetBagAndSlot=function() return 0,1 end}); BAGS[0][1]={itemID=600,stackCount=1}; flush(); ok(menu and not item("Disenchant"),"other item in the slot by the next frame")
  reset(); menu=nil; NOW=NOW+1; HandleModifiedItemClick(LINK(500),{IsBagAndSlot=function() return true end,GetBagAndSlot=function() return 0,1 end}); BAGS[0][1]={itemID=500,stackCount=1}; flush(); ok(menu and not item("Disenchant"),"twin in the slot by the next frame")
  BAGS[0][1]={itemID=600,stackCount=1}; menu=nil; S.ItemMenuShow(LINK(500),0,1); ok(not item("Disenchant"),"outside caller, wrong item")
  BAGS[0][1]={itemID=601,stackCount=1}; ok(not has(601,1,"Disenchant"),"legendary")
  reset(); fire("BAG_UPDATE_DELAYED"); flush(); S.ItemMenuCfg().mod="none"; ALT=false; menu=nil; BTN="RightButton"; NOW=NOW+1; C_Container.UseContainerItem(0,1); flush(); ok(menu and not item("Disenchant"),"no-key mode: no Disenchant"); S.ItemMenuCfg().mod="alt"; ALT=true
  -- a fight
  reset(); has(500,1,"Disenchant"); fire("PLAYER_REGEN_DISABLED"); COMBAT=true; ok(not B:IsShown() and not B.over,"gone in a fight"); UI:CloseMenu(); fire("BAG_UPDATE_DELAYED"); flush(); ok(has(500,1,"Disenchant").disabled,"greyed in a fight"); ok(not B:IsShown(),"none in a fight"); item("Disenchant").func(); COMBAT=false; fire("PLAYER_REGEN_ENABLED"); flush(); ok(not B:IsShown(),"doesn't come back")
  -- pick lock: the same way
  KNOWN[1804]=true; reset(); ok(has(400,2,"Pick lock") and not item("Open") and B.over.text.text_=="Pick lock","pick"); c1=secureClick(B); ok(c1[1]==1804 and c1.slot==2 and not CC_OpenAllButton:IsShown(),"picks that box, nothing pops up"); BAGS[0][2].locked=nil
  BAGS[0][3]={itemID=400,stackCount=1,hasLoot=true,locked=true}; ok(has(400,2,"Open") and not item("Open all"),"locked twin not counted"); BAGS[0][2].locked=true; BAGS[0][3].locked=nil; has(400,3,"Open").func(); ok(CC_OpenAllButton.attrs.item=="0 3","open skips the locked one"); CC_OpenAllButton:Hide(); ALT=false; BAGS[0]=keep; BAGS[7]=nil; KNOWN={}; fire("BAG_UPDATE_DELAYED"); flush()
  -- disenchant queue
  keep=BAGS[0]; KNOWN={[13262]=true}; ALT=true; CTRL=false
  local A,B2,C3={itemID=500,stackCount=1},{itemID=500,stackCount=1},{itemID=200,stackCount=1}
  local function set() BAGS[0]={A,B2,C3,{itemID=503,stackCount=1}} end set()
  local function de(sl) CTRL=true; click(BAGS[0][sl].itemID,0,sl,"RightButton"); CTRL=false end
  ok(has(500,1,"Disenchant multiple"),"menu line"); item("Disenchant multiple").func(); local Q=CC_DisenchantQueueButton
  ok(Q:IsShown() and Q.tmpl:find("Secure") and Q.text.text_:find("Green Axe") and S.ItemMenuIsDisenchantQueued(0,1) and not S.ItemMenuIsDisenchantQueued(0,2),"queued, its twin is not")
  ok(not secureClick(Q,true),"double-click on the line doesn't cast"); ok(has(500,1,"Take out of disenchant") and item("Disenchant") ,"take out line")
  UI:CloseMenu(); menu=nil; de(2); de(3); ok(not menu and Q.text.text_:find("+2 more") and not CC_ItemSpellLine:IsShown(),"shortcut adds, no menu"); de(4); ok(not S.ItemMenuIsDisenchantQueued(0,4),"a white item isn't added")
  local c=secureClick(Q); ok(c[2]==A and c[1]==13262,"first click: the first one"); c=secureClick(Q); ok(c[2]==A,"still there (interrupted): the same one")
  BAGS[0][1]=nil; ok(not secureClick(Q),"between: nothing"); fire("LOOT_OPENED"); ok(not Q:IsShown(),"loot first"); fire("BAG_UPDATE_DELAYED"); flush(); ok(not Q:IsShown(),"still looting"); fire("LOOT_CLOSED"); flush(); ok(Q:IsShown() and Q.text.text_:find("+1 more"),"then the next")
  BAGS[0]={C3,{itemID=500,stackCount=1},nil,B2}; ok(not secureClick(Q),"sorted, a twin in its slot: no cast"); flush(); ok(secureClick(Q)[2]==B2,"found again in its new slot")
  -- a fight
  fire("PLAYER_REGEN_DISABLED"); COMBAT=true; ok(not Q:IsShown(),"gone in a fight"); fire("BAG_UPDATE_DELAYED"); flush(); de(2); ok(not S.ItemMenuIsDisenchantQueued(0,2),"nothing added in a fight"); COMBAT=false; fire("PLAYER_REGEN_ENABLED"); flush(); ok(Q:IsShown(),"back after it")
  -- with Open all
  BAGS[0][3]={itemID=100,stackCount=1,hasLoot=true}; has(100,3,"Open").func(); ok(CC_OpenAllButton:IsShown() and not Q:IsShown(),"steps aside for Open all"); BAGS[0][3]=nil; fire("BAG_UPDATE_DELAYED"); flush(); ok(not CC_OpenAllButton:IsShown() and Q:IsShown(),"and comes back")
  -- one queue or the other
  S.ItemMenuQueueDelete(0,1,true); ok(S.ItemMenuIsQueued(0,1) and not S.ItemMenuIsDisenchantQueued(0,1),"to the delete queue"); de(1); ok(not S.ItemMenuIsQueued(0,1) and S.ItemMenuIsDisenchantQueued(0,1),"and back"); de(1); ok(not S.ItemMenuIsDisenchantQueued(0,1),"again takes it out")
  rightClick(Q); flush(); ok(not Q:IsShown() and not S.ItemMenuIsDisenchantQueued(0,4),"right-click clears")
  -- the item changed while the menu was open; busy item; not an enchanter; the keys open the menu
  ok(has(200,1,"Disenchant multiple"),"line"); BAGS[0][1]={itemID=200,stackCount=1}; item("Disenchant multiple").func(); ok(not Q:IsShown(),"moved: not queued")
  set(); de(1); de(3); Q:Hide(); local gi=C_Container.GetContainerItemInfo; C_Container.GetContainerItemInfo=function(b,s) local i=gi(b,s); if i and s==1 then i.isLocked=true end return i end; S.ItemMenuDisenchantSweep(); ok(secureClick(Q)[2]==C3,"a busy one waits"); C_Container.GetContainerItemInfo=gi
  -- review 2026-12-26: a click during a cast, on an item that got busy since, a drag cut short, Open all closed by its x
  S.ItemMenuDisenchantSweep(); CASTING="Disenchant"; ok(not secureClick(Q) and Q:IsShown(),"no second cast during one"); has(200,3,"Disenchant"); ok(not secureClick(CC_ItemSpellLine),"nor from the menu line"); CASTING=nil; UI:CloseMenu()
  C_Container.GetContainerItemInfo=function(b,s) local i=gi(b,s); if i and s==1 then i.isLocked=true end return i end; ok(not secureClick(Q),"locked since: no cast"); flush(); ok(secureClick(Q)[2]==C3,"moves on"); C_Container.GetContainerItemInfo=gi; flush(); S.ItemMenuDisenchantSweep()
  SHIFT=true; Q.scripts.OnDragStart(Q); SHIFT=false; ok(Q.mv,"dragging"); Q.scripts.PreClick(Q,"LeftButton",false); ok(not Q.attrs.type,"letting go isn't a click"); fire("PLAYER_REGEN_DISABLED"); COMBAT=true; ok(not Q.mv and not Q:IsShown() and S.ItemMenuCfg().disenchantAt,"a fight ends the drag"); Q.scripts.OnDragStop(Q); COMBAT=false; fire("PLAYER_REGEN_ENABLED"); flush(); ok(Q:IsShown() and secureClick(Q)[2]==A,"and it works after")
  BAGS[0][4]={itemID=100,stackCount=1,hasLoot=true}; has(100,4,"Open").func(); CC_OpenAllButton:Hide(); local t=NOW; flush(); NOW=t; ok(Q:IsShown() and not secureClick(Q,true),"back after Open all: not under a fast click"); ok(secureClick(Q)[2]==A,"then it works")
  S.ItemMenuSetUnwanted(500,true); S.ItemMenuSweep(true); ok(CC_UnwantedButton:IsShown() and CC_UnwantedButton.text.text_:find("Green Axe") and not CC_UnwantedButton.text.text_:find("more"),"unwanted: only the one that isn't queued"); S.ItemMenuSetUnwanted(500,false); S.ItemMenuSweep(true)
  BTN="RightButton"; CTRL=true; NOW=NOW+1; local loc={IsBagAndSlot=function() return true end,GetBagAndSlot=function() return 0,2 end}; HandleModifiedItemClick(LINK(500),loc); HandleModifiedItemClick(LINK(500),loc); CTRL=false; ok(S.ItemMenuIsDisenchantQueued(0,2),"one click seen twice counts once"); rightClick(Q)
  S.ItemMenuCfg().mod="altctrl"; menu=nil; de(1); ok(menu and item("Disenchant multiple") and not item("Ctrl+Alt+Right") and not Q:IsShown(),"Alt + Ctrl opens the menu when chosen"); UI:CloseMenu(); S.ItemMenuCfg().mod="alt"
  KNOWN={}; ok(not has(500,1,"Disenchant"),"no lines"); menu=nil; de(1); ok(not menu and not Q:IsShown(),"not an enchanter")
  -- without GUIDs: only the same slot counts
  KNOWN={[13262]=true}; local gg=C_Item.GetItemGUID; C_Item.GetItemGUID=nil; set(); de(1); ok(S.ItemMenuIsDisenchantQueued(0,1) and not S.ItemMenuIsDisenchantQueued(0,2),"no GUID: twin not queued"); de(2); ok(Q.text.text_:find("+1 more"),"both"); BAGS[0]={nil,nil,A,nil}; ok(not secureClick(Q),"no GUID, moved: no cast"); flush(); ok(not Q:IsShown(),"dropped"); C_Item.GetItemGUID=gg
  BAGS[0]=keep; KNOWN={}; ALT=false; UI:CloseMenu(); fire("BAG_UPDATE_DELAYED"); flush()
  for _,e in ipairs(ERR) do error("ERR "..e) end
  return n
end'''
def chat(l): return list(l.globals().CHAT.values())
def tex(l):
    t=l.globals().TEX; return [k for k in t.keys()] if t else []
# 1 solo
l=new(); ns=addon(l); g=l.globals()
g.fire('ADDON_LOADED','Other'); assert g.ItemRightClickMenuDB is None
g.fire('ADDON_LOADED','ItemRightClickMenu'); g.fire('PLAYER_LOGIN'); assert g.ItemRightClickMenu is not None
c=chat(l); assert sum('Alt + right-click' in x for x in c)==1,c
print('solo',l.execute(SUITE)(ns.S,True,ns.UI),'checks')
sl=g.SlashCmdList['ITEMRIGHTCLICKMENU']
for x in('','','on','off','on','minimap','minimap','help','  HELP '): sl(x)
b=g['ItemRightClickMenu_MinimapButton']; 
for x in('LeftButton','RightButton'): b.scripts.OnClick(b,x)
b.scripts.OnEnter(b); b.scripts.OnDragStart(b); b.scripts.OnUpdate(b); b.scripts.OnDragStop(b)
assert not list(g.ERR.values()),list(g.ERR.values()); assert g.CommandCenterDB is None
miss=[t for t in tex(l) if not (R.parent/(t.split('AddOns\\')[1].replace('\\','/')+'.tga')).exists()]; assert not miss,miss
assert not any('AddOns\\CommandCenter' in t for t in tex(l)); print('textures ok',len(tex(l)))
r=l.execute('''local c=ItemRightClickMenu.ItemMenuCfg(); local o={} for _,x in ipairs({{"none","right",true},{"none","left",true},{"none","right",false},{"ctrl","either",true}}) do c.mod,c.button,c.chatMod=x[1],x[2],x[3]; CHAT={}; SlashCmdList.ITEMRIGHTCLICKMENU("help"); o[#o+1]=CHAT[1] end c.mod,c.button,c.chatMod="alt","right",true; return table.concat(o,"\\n")'''); print(r)
# relogin keeps settings, no greeting; bridges
ser=l.eval('function() local function s(v) if type(v)~="table" then return type(v)=="string" and string.format("%q",v) or tostring(v) end local o={} for k,x in pairs(v) do o[#o+1]="["..s(k).."]="..s(x) end return "{"..table.concat(o,",").."}" end return s(ItemRightClickMenuDB) end')()
l=new(); g=l.globals(); l.execute('ItemRightClickMenuDB='+ser); ns=addon(l); g.OWN=ns
l.execute('CCBOAB={ItemMenuExtras={function(add,id) add({text="BOAB"..id}) end}}; PsstMessenger={MsgInsertLink=function(k,f) MSG=k return true end} CCMessenger={MsgInsertLink=function() error("old one") end}')
g.fire('ADDON_LOADED','ItemRightClickMenu'); g.fire('PLAYER_LOGIN'); assert chat(l)==[] or not any('Alt +' in x for x in chat(l))
r=l.execute('''local S=ItemRightClickMenu; local m; OWN.UI.Menu=function(_,_,i) m=i end; ALT=true; click(100,0,1); assert(m[#m].text=="BOAB100"); S.ItemMenuChatLink("L"); assert(MSG=="L"); PsstMessenger=nil; CCMessenger={MsgInsertLink=function(k) MSG="old"..k return true end}; S.ItemMenuChatLink("L"); assert(MSG=="oldL"); assert(ItemRightClickMenuDB.global.itemMenu.unwanted[300]==true); assert(#ERR==0); return "bridges ok"'''); print(r)
# 1b no ForeverDB; corrupt db
l=new(); g=l.globals(); l.execute('HAVEFDB=false ItemRightClickMenuDB={global={minimap=5,itemMenu="x"}}'); ns=addon(l); g.fire('ADDON_LOADED','ItemRightClickMenu'); g.fire('PLAYER_LOGIN')
l.execute('local S=ItemRightClickMenu; S.ItemMenuShowSource(100,LINK(100)); S:ShowItemMenu(); local a,b; for _,f in ipairs(FRAMES) do local t=f.text_; if type(t)=="string" then if t:find("get the free ForeverDB") then a=1; assert(not t:find("recorded")) end if t:find("it isn.t installed") then b=1 end end end assert(a and b); assert(#ERR==0,ERR[1])'); print('no ForeverDB ok')
if not CCD.exists():
    print('standalone ok (no Command Center clone: those tests left out)'); sys.exit()
# 2 inside CC (real UI/ItemDB of CC + mini core); extras list from BOAB loaded earlier
CORE='''local cc={db={global={theme="horde",itemMenu={mod="alt",unwanted={},chatModV2=true,chatMod=true}}},cmds={},revs={}}
CommandCenter=cc; CommandCenterDB=cc.db; local f=CreateFrame("Frame"); local h={}
function cc:On(e,fn) h[e]=h[e] or {}; table.insert(h[e],fn); f:RegisterEvent(e) end f:SetScript("OnEvent",function(_,e,...) for _,x in ipairs(h[e] or {}) do x(e,...) end end)
function cc:Listen() end function cc:RegisterTool() return true end function cc:Print(m) CHAT[#CHAT+1]=m end function cc:Debug(m) ERR[#ERR+1]=m end
function cc.Trim(s) return s end function cc:ModuleRev(n,r) cc.revs[n]=r end function cc:AddCommand(c,_,_,fn) cc.cmds[c]=fn end
cc.CollectDB=function() return {loot={},npc={},obj={},qst={},item={},vend={},sp={}} end cc.CollectEnabled=function() return true end cc.SetCollectEnabled=function() end cc.CollectStats=function() return {} end
return cc'''
l=new(); g=l.globals(); cc=l.execute(CORE)
for f in('UI.lua','ItemDB.lua'): load(l,CCD/f,'CommandCenter',cc)
idb=cc.IDB; ui=cc.UI; ns=addon(l); assert l.eval('function(a,b) return rawequal(a,b) end')(ns.S,cc) and l.eval('rawequal')(cc.IDB,idb) and l.eval('rawequal')(cc.UI,ui)
assert cc.revs.ItemMenu==10 and cc.revs.ItemDB==2 and g.ItemRightClickMenu is None and g.ItemRightClickMenuDB is None and g.SlashCmdList['ITEMRIGHTCLICKMENU'] is None and g['ItemRightClickMenu_MinimapButton'] is None
g.fire('ADDON_LOADED','ItemRightClickMenu'); g.fire('PLAYER_LOGIN'); print('inside CC',l.execute(SUITE)(cc,False,ns.UI),'checks'); cc.cmds.itemmenu()
l.execute('''KNOWN={[13262]=true} BAGS[0]={{itemID=500,stackCount=1}} ALT=true click(500,0,1) assert(CC_ItemSpellLine:IsShown()) CommandCenter.UI:Menu(nil,{{text="a"}}) assert(not CC_ItemSpellLine:IsShown() and not CC_ItemSpellLine.attrs.type)''')
assert g.CC_Confirm is None and g['ItemRightClickMenu_MinimapButton'] is None
# 3 old CC with ItemMenu built in
l=new(); g=l.globals(); cc=l.execute(CORE)
for f in('UI.lua','ItemDB.lua','ItemMenu.lua'): load(l,CCD/f,'CommandCenter',cc)
h=dict(g.HOOKS); ns=addon(l); assert ns.S is None and dict(g.HOOKS)==h and cc.revs.ItemMenu==3
g.fire('PLAYER_LOGIN'); assert sum('stays off' in x for x in chat(l))==1; print('old CC: steps aside')
# upvalue / globals written
import subprocess
print('all ok')
