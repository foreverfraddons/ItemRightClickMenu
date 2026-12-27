C_Item.GetItemInfo=function(x) local id=tonumber(x) or tonumber(tostring(x):match("item:(%d+)")); local i=ITEMS[id]; if i then return i[1],LINK(id),i[2],24,19,"Armor",i[4] or "Cloth",20,i[3],100+id,1234 end end
C_Item.GetItemIconByID=function(i) return 100+i end C_Item.GetItemGUID=function(l) return "G"..l[1]..l[2] end
C_Item.GetItemInfoInstant=function(id) return id,"","",(ITEMS[id] or {})[3],1,4,0 end
ITEMS={[100]={"Big-mouth Clam",1,""},[200]={"Robe of the Moccasin",2,"INVTYPE_CHEST"},[300]={"Tattered Cloth Vest of the Exceptionally Long Name That Goes On",0,"INVTYPE_CHEST"},[301]={"Ruined Pelt",0,""},[302]={"Broken Fang",0,""},[303]={"Chipped Claw",0,""},[304]={"Linen Cloth",1,""},[305]={"Cracked Egg Shells",0,""},[306]={"Ripped Wing Webbing",0,""}}
QC={[0]="ff9d9d9d","ffffffff","ff1eff00","ff0070dd","ffa335ee"}
ITEM_QUALITY_COLORS={} for i=0,4 do ITEM_QUALITY_COLORS[i]={hex="|c"..QC[i]} end
function LINK(id) return "|c"..QC[ITEMS[id][2]].."|Hitem:"..id.."|h["..ITEMS[id][1].."]|h|r" end
BAGS={[0]={{itemID=100,stackCount=5,hasLoot=true},{itemID=200,stackCount=1},{itemID=300,stackCount=3},{itemID=304,stackCount=12}}}
C_Container={GetContainerNumSlots=function(b) return BAGS[b] and 4 or 0 end,GetContainerItemInfo=function(b,s) local i=BAGS[b] and BAGS[b][s]; if i then return {itemID=i.itemID,stackCount=i.stackCount,hasLoot=i.hasLoot,hyperlink=LINK(i.itemID)} end end,PickupContainerItem=function() end,UseContainerItem=function() end}
C_SpellBook={IsSpellKnown=function(s) return s==13262 end} function GetProfessions() end
C_TooltipInfo={GetBagItem=function() return {lines={}} end} ItemLocation={CreateFromBagAndSlot=function(_,b,s) return {b,s} end}
function IsShiftKeyDown() return false end function GetMouseButtonClicked() return "RightButton" end
function hooksecurefunc(a,b,c) local t,k,f; if type(a)=="table" then t,k,f=a,b,c else t,k,f=_G,a,b end local o=assert(t[k]); t[k]=function(...) local r=o(...); f(...); return r end end
function HandleModifiedItemClick() end function SetItemRef() end function CursorHasItem() return false end function ClearCursor() end
function DressUpItemLink() end function GetCoinTextureString(c) return math.floor(c/100).."s "..(c%100).."c" end
wipe=function(t) for k in pairs(t) do t[k]=nil end return t end tinsert=table.insert
C_Map={GetMapInfo=function(m) return {name="Durotar",mapID=m} end,GetBestMapForUnit=function() return 1411 end,GetPlayerMapPosition=function() return {GetXY=function() return .5,.5 end} end}
C_AddOns.GetAddOnMetadata=function() return "1.4.0" end
function GetPhysicalScreenSize() return 1920,1080 end
UnitCastingInfo=function() end
ForeverDB={ meta={build="2026-12-27"}, npc={[7]={"Venture Co. Drudger",nil,5,6},[8]={"Kolkar Bloodcharger",nil,17,18}}, obj={[9]={"Battered Chest"}}, quest={[3]={"Lost in Battle",5,3}}, qg={[3]={"c7"}}, item={[200]={"Robe",1}},
 drop={[200]={7,2500,8,120}}, odrop={[200]={9,30}}, idrop={[200]={100,100}}, vend={[200]={7}}, rew={[200]={3}}, start={}, world={}, skin={[200]={7,5000}}, gold={[7]={10,1,20,99}},
 spm={c7={[1411]={500,510,600,610}},o9={[1411]={100,100}}}, vp={[7]={[200]={5,1,2,"tok"}}} }
METHODS.SimpleSliderAPI=METHODS.SimpleSliderAPI or {SetOrientation=true,SetThumbTexture=true,GetThumbTexture=true,SetMinMaxValues=true,SetValueStep=true,SetObeyStepOnDrag=true,SetValue=true,GetValue=true}
