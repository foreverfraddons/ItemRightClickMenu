from v import *
import sys
def go(tag,pre):
    s=V(); pre(s); s.addon(); S='ItemRightClickMenu'
    s.x('local c=ItemRightClickMenu.ItemMenuCfg(); for i=300,303 do c.unwanted[i]=true end c.unwanted[305]=true c.unwanted[306]=true')
    s.x('ItemRightClickMenu:ShowItemMenu()'); s.step(1); s.x('T.press(NS.LK and CC_ItemMenu.tbl.rows[2])'); s.chk(); s.png(f'{tag}_settings.png','CC_ItemMenu',1.5)
    s.x('T.cx,T.cy=400,800; ItemRightClickMenu.ItemMenuShow(LINK(200),0,2)'); s.step(1); s.chk()
    s.x('MENUF=nil for _,f in ipairs(T.frames) do if f.buttons and f:IsVisible() then MENUF=f end end'); s.png(f'{tag}_menu.png','MENUF',1.5)
    s.x('NS.UI:CloseMenu() ItemRightClickMenu.ItemMenuShowSource(200,LINK(200))'); s.step(1); s.chk(); s.png(f'{tag}_source.png','CC_ItemSource',1.3)
    s.x('for _,f in ipairs(T.frames) do if f.data and f.data.kind=="npc" then ItemRightClickMenu.ItemMenuShowDetail(f.data) break end end'); s.step(1); s.chk(); s.png(f'{tag}_detail.png','CC_ItemSourceDetail',1.3)
    s.x('NS.UI:CopyBox("Wowhead link","https://www.wowhead.com/forever/item=200","Ctrl+C to copy, then paste it in your browser")'); s.png(f'{tag}_copy.png','ItemRightClickMenu_Copy',1.3)
    s.x('NS.UI:Confirm("Mark "..LINK(200).." as unwanted?\\n\\n|cff888888Whenever one lands in your bags, a button pops up - each click deletes one (the game only allows one delete per click). Undo it in the settings.|r",nil,"Mark unwanted")'); s.png(f'{tag}_confirm.png','ItemRightClickMenu_Confirm',1.3)
    s.x('ItemRightClickMenu.ItemMenuSweep(true) ItemRightClickMenu.ItemMenuQueueDisenchant(0,2,true)'); s.step(1); s.chk()
    for n in('CC_UnwantedButton','CC_DisenchantQueueButton'): s.png(f'{tag}_{n}.png',n,1.5)
    return s
go('own',lambda s:None); go('q',lambda s:s.questicus()); go('mid',lambda s:s.questicus('{theme="midnight",corners="round"}'))
s=V(); s.questicus(); s.x('''local T=Questicus.T; REF=T.Window("REF",480,300,"Questicus options"); local y=-40
local h=T.Text(REF,15,T.c.gold); h:SetPoint("TOPLEFT",16,y); h:SetText("The guide"); local a=T.Text(REF,11,T.c.dim); a:SetPoint("TOPLEFT",16,y-22); a:SetText("What the guide window shows and how it behaves.")
local g=T.Text(REF,12,T.c.gold); g:SetPoint("TOPLEFT",16,y-50); g:SetText("Window")
for i=1,3 do local c=T.Check(REF,"A setting with a name "..i,function() return i<3 end,function() end); c:SetPoint("TOPLEFT",24,y-50-20-(i-1)*23) end
local s=T.Segments(REF,{{1,"Small"},{2,"Normal"},{3,"Large"}},function() return 2 end,function() end,72); s:SetPoint("TOPLEFT",24,y-150)
local b=T.Button(REF,"Reset position",130,24); b:SetPoint("TOPLEFT",24,y-185); local sl=T.Slider(REF,0,12,1,function() return 5 end,function() end,nil,150); sl:SetPoint("TOPLEFT",24,y-220)'''); s.png('ref.png','REF',1.5)
