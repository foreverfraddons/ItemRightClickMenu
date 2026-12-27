from v import *
s=V(); s.questicus(); s.addon()
r=s.x(r'''local n=0 local function ok(c,m) n=n+1 if not c then error("FAIL "..m,2) end end
local S,UI,LK=ItemRightClickMenu,NS.UI,NS.LK; local T9=T local function near(a,b) return math.abs(a-b)<.01 end
local c=S.ItemMenuCfg(); for _,i in ipairs({300,301,302,303,305,306,100}) do c.unwanted[i]=true end
S:ShowItemMenu(); T.step(1); local w=CC_ItemMenu
-- every part inside the window, in order, none over another
local function rect(f) local l,b,x,h=T.rect(f) return l,b,l+x,b+h end
local wl,wb,wr,wt=rect(w); local low=wt
for _,f in ipairs({w.on,w.btn,w.mod,w.chatMod,w.auto,w.tell,w.tbl,w.round,w.recInfo}) do local l,b,r,t=rect(f); ok(l>=wl+8 and r<=wr-8 and b>wb+8 and t<=low+1,"laid out"); low=b end
-- the picked mouse button / key are saved
T.press(w.btn.btns[2]); ok(c.button=="left","left"); T.press(w.btn.btns[1]); ok(c.button=="right","right")
local function menu() for _,f in ipairs(T.frames) do if f.buttons and f:IsVisible() then return f end end end
T.press(w.mod); local m=menu(); ok(m and #m.buttons>=7 and m.buttons[1].dot:IsShown() and not m.buttons[2].dot:IsShown(),"key menu"); T.press(m.buttons[2]); ok(c.mod=="ctrl" and not menu() and w.mod.label:GetText()=="Ctrl","key picked")
T.press(w.mod); ok(menu(),"open"); T9.fireOn(w.mod,"OnClick","LeftButton"); ok(not menu(),"again closes"); c.mod="alt"; S:RefreshItemMenu(); ok(w.mod.label:GetText()=="Alt","shown")
-- list: scroll, sort, pick, unmark
local L=w.tbl; ok(L.bar:IsShown() and L.rows[1].item,"bar"); T9.fireOn(L,"OnMouseWheel",-1); ok(L.offset==2,"wheel stops at the end "..L.offset); T9.fireOn(L,"OnMouseWheel",1); ok(L.offset==0,"back")
T.press(L.heads[2]); T.press(L.heads[2]); ok(L.rows[1].item.id==100,"by count, most first "..L.rows[1].item.id); T.press(L.heads[1]); ok(L.rows[1].item.id==100,"by name")
T.press(L.rows[2]); local id=L.rows[2].item.id; ok(L.rows[2].sel:IsShown() and not L.rows[1].sel:IsShown(),"picked"); c.unwanted[306]=nil; S:RefreshItemMenu(); ok(L.selected and L.selected.id==id,"stays picked")
local b for _,f in ipairs(T.frames) do if f.label and f.label:GetText()=="Unmark selected" then b=f end end T.press(b); ok(not c.unwanted[id] and not L.selected,"unmarked"); T.press(b)
-- Questicus' colours, live
local function bodycol() return w.bg.p.C.__vc end local Q=Questicus.T
ok(near(bodycol()[1],Q.c.bg[1]) and near(w.title.__tc[1],Q.c.gold[1]),"same colours"); Questicus.db.look={theme="forest"}; Q.Apply(); T.step(.2); ok(near(bodycol()[2],0x18/255) and near(bodycol()[2],Q.c.bg[2]) and near(w.title.__tc[3],Q.c.gold[3]),"follows a new theme")
local r0=w.bg.rr; Questicus.db.look={theme="forest",corners="square"}; Q.Apply(); T.step(.2); ok(w.bg.rr==0 and r0>0,"and its corners")
Q.FONT="Fonts\\ARIALN.TTF"; Q.FONT0=Q.FONT Q.Apply(); T.step(.2); ok(w.title.__font==Q.FONT,"and its font")
-- round corners: your own, reset, CollectiveUI's
w.round.slider:SetValue(12); T.step(.2); ok(c.round==12 and w.bg.rr>10 and w.roundReset:IsShown() and not w.roundWho:IsShown(),"12"); w.round.slider:SetValue(0); T.step(.2); ok(c.round==0 and w.bg.rr==0,"0")
T.press(w.roundReset); T.step(.2); ok(c.round==nil and not w.roundReset:IsShown() and w.roundWho:GetText()=="the same as Questicus","reset")
c.round=3; TheCollectiveHub={round=9}; w:Hide(); S:ShowItemMenu(); T.step(.2); ok(math.abs(w.bg.rr-9)<1 and w.roundWho:GetText()=="set in CollectiveUI" and c.round==3,"CollectiveUI first "..w.bg.rr); w.round.slider:SetValue(5); ok(c.round==3,"not changed from here"); TheCollectiveHub=nil; w:Hide(); S:ShowItemMenu(); T.step(.2); ok(math.abs(w.bg.rr-3)<1,"own again"); c.round=nil
c.round="x"; ok(select(2,LK.Roundness())==nil,"broken value ignored"); c.round=nil
-- a fight with everything open: colours change, corners change, nothing protected is touched
S.ItemMenuSweep(true); S.ItemMenuQueueDisenchant(0,2,true); T.step(1); ok(CC_DisenchantQueueButton:IsShown(),"queue button")
S.ItemMenuShow(LINK(200),0,2); T.step(1); ok(CC_ItemSpellLine:IsShown(),"line"); local l,b1,x,h=T.rect(CC_ItemSpellLine); local m=menu(); local l2,b2=T.rect(m.buttons[2]); ok(m.buttons[2].text:GetText()=="Disenchant" and near(l,l2) and near(b1,b2),"lies on it")
T.combatOn(); Questicus.db.look={theme="ember"}; Q.Apply(); T.step(1); w.round.slider:SetValue(7); T.step(1); UI:CloseMenu(); UI:Confirm("a",nil,"b"); S.ItemMenuShow(LINK(200),0,2); T.step(1); UI:CloseMenu(); w:Hide(); S:ShowItemMenu(); T.step(1); ok(ItemRightClickMenu_Confirm:IsShown() and #T.blocked==0,"blocked: "..tostring(T.blocked[1])); T.combatOff(); T.step(2)
ok(CC_DisenchantQueueButton:IsShown() and #T.blocked==0,"back after the fight")
c.round=nil; Questicus.db.look={corners="round"}; Q.Apply(); T.step(1); ok(w.round.val:GetText()=="8","number follows Questicus "..tostring(w.round.val:GetText()))
c.round=nil; TheCollectiveHub={round=12}; T.step(1); T.step(1); ok(math.abs(w.bg.rr-12)<1 and w.roundWho:GetText()=="set in CollectiveUI","live from CollectiveUI "..w.bg.rr)
TheCollectiveHub.round=2; UI:CopyBox("n","words"); ok(math.abs(ItemRightClickMenu_Copy.bg.rr-2)<1,"right the first time"); TheCollectiveHub=nil; local e=ItemRightClickMenu_Copy.edit; e:SetText("typed"); T9.fireOn(e,"OnTextChanged",true); ok(e:GetText()=="words","can't be typed over")
SlashCmdList.ITEMRIGHTCLICKMENU("theme fel"); SlashCmdList.ITEMRIGHTCLICKMENU("")
return n''')
s.chk(); print('look',r,'checks')
