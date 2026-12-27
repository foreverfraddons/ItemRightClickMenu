-- a strict stand-in for the WoW Forever client (Lua 5.1 through lupa). Only documented widget methods exist.
STRATA = { BACKGROUND = 1, LOW = 2, MEDIUM = 3, HIGH = 4, DIALOG = 5 }
INSTANCE_RESET_SUCCESS = "%s has been reset."
T = { now = 1000, timers = {}, frames = {}, errors = {}, chat = {}, sent = {}, blocked = {}, combat = false, lockdown = false, encounter = false, units = {}, meter = {}, events = {} }
local M = METHODS          -- { [api] = { method = true } } from Python
-- ------------------------------------------------------------ secret values
local SEC = {}
local function nope() error("attempt to use a secret value", 2) end
local secmt = { __index = nope, __newindex = nope, __concat = nope, __add = nope, __sub = nope, __lt = nope, __le = nope, __eq = nope, __call = nope, __unm = nope, __mul = nope, __div = nope, __tostring = nope, __len = nope }
function T.secret() local s = newproxy(true); local mt = getmetatable(s); for k, v in pairs(secmt) do mt[k] = v end; SEC[s] = true; return s end
function issecretvalue(v) return SEC[v] == true end
-- ------------------------------------------------------------ widgets
local KIND = {
  Texture = { "SimpleObjectAPI", "SimpleFrameScriptObjectAPI", "SimpleScriptRegionAPI", "SimpleScriptRegionResizingAPI", "SimpleRegionAPI", "SimpleTextureBaseAPI", "SimpleTextureAPI", "SimpleAnimatableObjectAPI" },
  FontString = { "SimpleObjectAPI", "SimpleFrameScriptObjectAPI", "SimpleScriptRegionAPI", "SimpleScriptRegionResizingAPI", "SimpleRegionAPI", "SimpleFontStringAPI", "SimpleAnimatableObjectAPI" },
  Line = { "SimpleObjectAPI", "SimpleFrameScriptObjectAPI", "SimpleScriptRegionAPI", "SimpleRegionAPI", "SimpleTextureBaseAPI", "SimpleLineAPI", "SimpleAnimatableObjectAPI" },
  Frame = { "SimpleObjectAPI", "SimpleFrameScriptObjectAPI", "SimpleScriptRegionAPI", "SimpleScriptRegionResizingAPI", "SimpleFrameAPI", "SimpleAnimatableObjectAPI" },
}
local function ext(t, ...) local o = {}; for _, v in ipairs(KIND[t]) do o[#o + 1] = v end; for _, v in ipairs({ ... }) do o[#o + 1] = v end return o end
KIND.Button = ext("Frame", "SimpleButtonAPI"); KIND.ScrollFrame = ext("Frame", "SimpleScrollFrameAPI"); KIND.EditBox = ext("Frame", "SimpleEditBoxAPI")
KIND.StatusBar = ext("Frame", "SimpleStatusBarAPI")
KIND.PlayerModel = ext("Frame", "SimpleModelAPI", "FrameAPICharacterModelBase"); KIND.Minimap = KIND.Frame; KIND.MaskTexture = KIND.Texture
local X = {}               -- implementations
local id = 0
local function protectedDeep(f)
  if f.__secure then return true end
  for _, c in ipairs(f.__kids) do if c.__frame and protectedDeep(c) then return true end end
  -- something secure anchored to it
  for _, s in ipairs(T.secureFrames or {}) do for _, p in ipairs(s.__pts) do if p[2] == f then return true end end end
  return false
end
local function guard(f, what)
  if T.combat and f.__frame and protectedDeep(f) then T.blocked[#T.blocked + 1] = what .. " on " .. tostring(f.__name or f.__kind); error("ADDON_ACTION_BLOCKED " .. what .. " " .. tostring(f.__name or f.__kind), 3) end
end
local function plain(v, w) if SEC[v] then error("secret passed to " .. w, 3) end end
local has = {}
local function allowed(kind, k)
  has[kind] = has[kind] or {}
  if has[kind][k] == nil then
    local ok = false
    for _, api in ipairs(KIND[kind]) do if M[api] and M[api][k] then ok = true break end end
    has[kind][k] = ok
  end
  return has[kind][k]
end
local mt = { __index = function(t, k)
  if type(k) == "string" and k:find("^[A-Z]") and not rawget(t, k) then
    local kind = rawget(t, "__kind")
    if kind and not allowed(kind, k) then return nil end          -- as in the game: the method doesn't exist
    if X[k] then return X[k] end
    return function() end
  end
end }
local function region(kind, parent)
  id = id + 1
  local r = { __kind = kind, __parent = parent, __shown = true, __pts = {}, __kids = {}, __scripts = {}, __id = id, __alpha = 1, __scale = 1, __attr = {} }
  if parent then parent.__kids[#parent.__kids + 1] = r end
  return setmetatable(r, mt)
end
function CreateFrame(kind, name, parent, template)
  if kind == 'Cooldown' or kind == 'Minimap' then kind = 'Frame' end
  assert(KIND[kind], "unknown frame type " .. tostring(kind))
  if T.combat and template and template:find("Secure") then error("secure frame made in combat") end
  local f = region(kind, parent)
  f.__frame, f.__name, f.__level, f.__strata = true, name, parent and (parent.__level or 0) + 1 or 0, nil
  if template and template:find("Secure") then f.__secure = true; T.secureFrames = T.secureFrames or {}; table.insert(T.secureFrames, f) end
  if name then _G[name] = f end
  T.frames[#T.frames + 1] = f
  return f
end
local function fire(f, s, ...) local h = f.__scripts[s]; if h then local ok, e = xpcall(function(...) return h(...) end, function(m) return m .. "\n" .. debug.traceback() end, f, ...); if not ok then T.errors[#T.errors + 1] = s .. ": " .. tostring(e) end end end
function T.fireOn(f, s, ...) return fire(f, s, ...) end
if true then local ox = xpcall; xpcall = function(fn, eh, ...) local a, n = { ... }, select("#", ...); return ox(function() return fn(unpack(a, 1, n)) end, eh) end end
local function vis(f) while f do if not f.__shown then return false end f = f.__parent end return true end
local function cascade(f, s) if f.__frame then fire(f, s) end for _, k in ipairs(f.__kids) do if k.__shown and k.__frame then cascade(k, s) end end end
function X:Show() guard(self, "Show"); if self.__shown then return end self.__shown = true; if vis(self) then cascade(self, "OnShow") end end
function X:Hide() guard(self, "Hide"); if not self.__shown then return end local v = vis(self); self.__shown = false; if v then cascade(self, "OnHide") end end
function X:SetShown(v) plain(v, "SetShown"); if v then self:Show() else self:Hide() end end
function X:IsShown() return self.__shown end
function X:IsVisible() return vis(self) end
function X:SetSize(w, h) guard(self, "SetSize"); self.__w, self.__h = w, h; self.__ver = T.now end
function X:SetWidth(w) guard(self, "SetWidth"); if w == 0 and self.__kind == "FontString" then w = nil end self.__w = w end
function X:SetHeight(h) guard(self, "SetHeight"); if h == 0 and self.__kind == "FontString" then h = nil end self.__h = h end
function X:SetScale(s) guard(self, "SetScale"); self.__scale = s end
function X:IsUnderMouse() local l, b, w, h = T.rect(self); local k, x, y = self:GetEffectiveScale(), T.cx or 0, T.cy or 0; return l and x >= l * k and x <= (l + w) * k and y >= b * k and y <= (b + h) * k end
function X:GetScale() return self.__scale end
function X:GetEffectiveScale() local s, f = 1, self; while f do s = s * (f.__scale or 1); f = f.__parent end return s end
function X:ClearAllPoints() guard(self, "ClearAllPoints"); self.__pts = {} end
function X:SetAllPoints(o) guard(self, "SetAllPoints"); self.__pts = { { "TOPLEFT", o or self.__parent, "TOPLEFT", 0, 0 }, { "BOTTOMRIGHT", o or self.__parent, "BOTTOMRIGHT", 0, 0 } } end
function X:SetPoint(p, a, b, c, d)
  guard(self, "SetPoint")
  local rel, rp, x, y = self.__parent, p, 0, 0
  if type(a) == "table" then rel = a; if type(b) == "string" then rp, x, y = b, c or 0, d or 0 else x, y = b or 0, c or 0 end
  elseif type(a) == "number" then x, y = a, b or 0
  elseif a == nil and type(b) == "string" then rp, x, y = b, c or 0, d or 0 end
  for i, q in ipairs(self.__pts) do if q[1] == p then table.remove(self.__pts, i) break end end
  self.__pts[#self.__pts + 1] = { p, rel, rp, x, y }
end
function X:GetNumPoints() return #self.__pts end
local FX = { LEFT = 0, TOPLEFT = 0, BOTTOMLEFT = 0, RIGHT = 1, TOPRIGHT = 1, BOTTOMRIGHT = 1, CENTER = .5, TOP = .5, BOTTOM = .5 }
local FY = { TOP = 1, TOPLEFT = 1, TOPRIGHT = 1, BOTTOM = 0, BOTTOMLEFT = 0, BOTTOMRIGHT = 0, CENTER = .5, LEFT = .5, RIGHT = .5 }
-- rect in own scale units: l, b, w, h
function T.rect(f, depth)
  depth = depth or 0
  if depth > 60 then error("anchor loop at " .. tostring(f.__name or f.__kind)) end
  if f == UIParent then return 0, 0, 1600, 900 end
  local es = f:GetEffectiveScale()
  local xs, ys = {}, {}
  local ox, oy = 0, 0
  if f.__scrollparent then local s = f.__scrollparent; local l, b, w, h = T.rect(s, depth + 1); return l, b + h - (f.__h or 0) + (s.__vs or 0), f.__w or 0, f.__h or 0 end
  for _, p in ipairs(f.__pts) do
    local l, b, w, h = T.rect(p[2], depth + 1)
    if l then
      local k = p[2]:GetEffectiveScale() / es
      local px, py = (l + w * FX[p[3]]) * k + p[4], (b + h * FY[p[3]]) * k + p[5]
      -- a point in the middle of an axis only fixes that axis when nothing else does
      xs[#xs + 1] = { FX[p[1]], px }; ys[#ys + 1] = { FY[p[1]], py }
    end
  end
  if #xs == 0 then return nil end
  local function solve(t, size)
    local lo, hi, mid
    for _, v in ipairs(t) do if v[1] == 0 then lo = v[2] elseif v[1] == 1 then hi = v[2] else mid = v[2] end end
    if lo and hi then return lo, hi - lo end
    size = size()
    if lo then return lo, size elseif hi then return hi - size, size else return mid - size / 2, size end
  end
  local tw
  local l, w = solve(xs, function() if f.__kind == "FontString" and not f.__w then return (T.textwidth(f)) end return f.__w or 0 end)
  f.__rw = w
  local b, h = solve(ys, function() if f.__kind == "FontString" and not f.__h then return T.textheight(f, w) end return f.__h or 0 end)
  return l, b, w, h
end
function X:GetLeft() return (T.rect(self)) end
function X:GetBottom() local _, b = T.rect(self); return b end
function X:GetTop() local _, b, _, h = T.rect(self); return b and b + h end
function X:GetRight() local l, _, w = T.rect(self); return l and l + w end
function X:GetCenter() local l, b, w, h = T.rect(self); if l then return l + w / 2, b + h / 2 end end
function X:GetPoint(i) local p = self.__pts[i or 1]; if p then return p[1], p[2], p[3], p[4], p[5] end end
function X:GetRect() return T.rect(self) end
function X:SetID(n) self.__id_ = n end
function X:GetID() return self.__id_ or 0 end
function X:GetWidth() if self.__w then return self.__w end local _, _, w = T.rect(self); return w or 0 end
function X:GetHeight() if self.__h then return self.__h end local _, _, _, h = T.rect(self); return h or 0 end
function X:GetChildren() local o={}; for _,k in ipairs(self.__kids) do if k.__frame then o[#o+1]=k end end return unpack(o) end
function X:GetRegions() local o={}; for _,k in ipairs(self.__kids) do if not k.__frame then o[#o+1]=k end end return unpack(o) end
function X:GetName() return self.__name end
function X:GetParent() return self.__parent end
function X:SetFrameLevel(l) guard(self, "SetFrameLevel"); self.__level = l end
-- (a toplevel window is lifted over the others of its strata; GetFrameLevel doesn't tell)
function T.reallevel(f) local n, q = f.__level or 0, f; while q do n = n + (q.__raised or 0); q = q.__parent end return n end
function X:GetRaisedFrameLevel() return T.reallevel(self) end
function X:GetFrameLevel() return self.__level or 0 end
function X:SetFrameStrata(s) guard(self, "SetFrameStrata"); self.__strata = s end
function X:GetFrameStrata() local f = self; while f do if f.__strata then return f.__strata end f = f.__parent end return "MEDIUM" end
function X:SetAlpha(a) if SEC[a] then a = T.reveal[a] end self.__alpha = a end
function X:GetAlpha() return self.__alpha end
function X:SetScript(n, fn) self.__scripts[n] = fn end
function X:GetScript(n) return self.__scripts[n] end
function X:HookScript(n, fn) local o = self.__scripts[n]; self.__scripts[n] = function(...) if o then o(...) end fn(...) end end
function X:SetAttribute(k, v) guard(self, "SetAttribute"); self.__attr[k] = v end
function X:GetAttribute(k) return self.__attr[k] end
function X:RegisterEvent(e) if e:find("COMBAT_LOG") then T.errors[#T.errors + 1] = "FORBIDDEN event " .. e end T.events[e] = T.events[e] or {}; T.events[e][self] = true end
function X:CreateTexture(_, layer, _, sub) local t = region("Texture", self); t.__layer, t.__sub = layer or "ARTWORK", sub or 0; return t end
function X:CreateFontString(_, layer) local t = region("FontString", self); t.__layer = layer or "ARTWORK"; t.__sub = 0; return t end
function X:CreateLine(_, layer) local t = region("Line", self); t.__layer, t.__sub = layer or "ARTWORK", 0; return t end
function X:SetDrawLayer(l, s) self.__layer, self.__sub = l, s or 0 end
function X:SetTexture(p) self.__tex, self.__col = p, nil end
function X:SetColorTexture(r, g, b, a) assert(type(r) == "number" and type(g) == "number" and type(b) == "number", "SetColorTexture"); self.__col, self.__tex = { r, g, b, a or 1 }, nil end
function X:SetVertexColor(r, g, b, a) assert(type(r) == "number" and type(b) == "number"); self.__vc = { r, g, b, a or 1 } end
function X:SetTexCoord(l, r, t, b) assert(type(l) == "number"); self.__tc4 = { l, r, t, b } end
function X:SetGradient(_, a, b) self.__grad = { a, b } end
function CreateColor(r, g, b, a) return { r = r, g = g, b = b, a = a } end
local anim; anim = setmetatable({}, { __index = function(_, k) return function() if k:find("^Create") then return anim end if k:find("^Is") then return false end return 0 end end, __newindex = function() end })
function X:CreateAnimationGroup() return anim end
if not X.CreateLine then function X:CreateLine() return self:CreateTexture() end end
if not X.CreateMaskTexture then function X:CreateMaskTexture() return region("MaskTexture", nil) end end
function X:SetRotation(a) self.__rot = a end
function X:SetFont(p, s) assert(type(p) == "string" and type(s) == "number" and s > 0, "SetFont"); self.__font = s; self.__bold = p:find("Bold") and true or false; return true end
function X:SetMinMaxValues(a, b) self.__max = b end
function X:SetValue(v) self.__val = v end
function X:GetFont() return "Fonts\\FRIZQT__.TTF", self.__font or 12, "" end
function X:SetText(t) if SEC[t] then self.__text = T.reveal[t] or "<secret>"; self.__hid = true return end if t ~= nil then assert(type(t) == "string" or type(t) == "number", "SetText got " .. type(t)); if type(t) == "string" then local bad = t:match("|c%x%x%x%x%x%x%x%x[^|]-$"); if self.__kind == "FontString" and bad then T.errors[#T.errors + 1] = "unclosed colour: " .. t end end end self.__text = t and tostring(t) or "" end
function X:GetText() return self.__text or "" end
function T.type(b, text, key) b.__focus = true; T.fireOn(b, "OnEditFocusGained"); b.__text = text; T.fireOn(b, "OnTextChanged", true); if key == "Enter" then T.fireOn(b, "OnEnterPressed") end end
function X:SetTextColor(r, g, b) assert(type(r) == "number" and type(g) == "number" and type(b) == "number"); self.__tc = { r, g, b } end
function X:SetJustifyH(j) self.__jh = j end
function X:SetJustifyV(j) self.__jv = j end
function X:SetWordWrap(v) self.__nowrap = not v end
function X:SetSpacing(s) self.__spacing = s end
function X:GetStringHeight() if self.__hid then error("measuring hidden text") end local w = self.__w; if not w then local _, _, rw = T.rect(self); w = rw end return T.textheight(self, w or 0) end
function X:SetFormattedText(fmt, ...)
  local a, hid = { ... }, nil
  for i = 1, select("#", ...) do if SEC[a[i]] then a[i] = T.reveal[a[i]] or "<secret>"; hid = true end end
  self.__text = fmt:format(unpack(a, 1, select("#", ...))); self.__hid = self.__hid or hid
end
function X:SetAlphaFromBoolean(v, a, b) local r = v; if SEC[v] then r = T.reveal[v] end assert(type(r) == "boolean", "SetAlphaFromBoolean " .. type(r)); self.__alpha = r and a or b end
function X:SetTimerDuration(d) assert(d ~= nil and (SEC[d] or type(d) == "table"), "SetTimerDuration"); self.__timer = d; self.__val, self.__max = 0.6, 1 end
function X:SetStatusBarTexture(p) assert(p) self.__bartex = p end
function X:SetStatusBarColor(r, g, b, a) assert(type(r) == "number") self.__barcol = { r, g, b, a or 1 } end
function X:GetStringWidth() if self.__hid then error("measuring hidden text") end return (T.textwidth(self)) end
function X:SetThickness(t) self.__thick = t end
function X:SetStartPoint(p, rel, x, y) self.__a = { p, rel, x or 0, y or 0 } end
function X:SetEndPoint(p, rel, x, y) self.__b = { p, rel, x or 0, y or 0 } end
function X:SetScrollChild(c) self.__child = c; c.__scrollparent = self end
function X:SetVerticalScroll(v) self.__vs = v end
function X:GetVerticalScroll() return self.__vs or 0 end
function X:SetMovable(v) self.__movable = v end
function X:StartMoving() guard(self, "StartMoving"); assert(self.__movable, "not movable") end
function X:StopMovingOrSizing() guard(self, "StopMovingOrSizing") end
function X:RegisterForClicks(...) self.__clicks = { ... } end
function X:SetFocus() self.__focus = true end
function X:ClearFocus() if self.__focus then self.__focus = nil; fire(self, "OnEditFocusLost") end end
function X:IsMouseOver() return X.IsUnderMouse(self) end
function X:HasFocus() return self.__focus == true end
function X:SetClampRectInsets(l,r,t,b) if T.combat and self.__protected then T.blocked[#T.blocked+1]="SetClampRectInsets" end self.__clamp={l,r,t,b} end
function X:SetCreature(i) assert(type(i) == "number") self.__creature = i end
-- text size (python measures)
function T.textwidth(f) return MEASURE(f.__text or "", f.__font or 12, 0, f.__bold) end
function T.textheight(f, w) local _, h = MEASURE(f.__text or "", f.__font or 12, f.__nowrap and 0 or (w or 0), f.__bold); local lines = h; return lines * ((f.__font or 12) * 1.17) + (lines - 1) * (f.__spacing or 0) end
-- ------------------------------------------------------------ globals
UIParent = CreateFrame("Frame", "UIParent"); UIParent.__w, UIParent.__h = 1600, 900
Minimap = CreateFrame("Minimap", "Minimap", UIParent); Minimap:SetSize(140, 140); Minimap:SetPoint("TOPRIGHT", -20, -20)
GameFontNormal = region("FontString", UIParent); GameFontNormal.__font = 12; GameFontNormal.__shown = false
GameTooltip = { SetOwner = function(_, o) T.tip = {}; assert(o) end, AddLine = function(_, t) assert(type(t) == "string", "tip line " .. type(t)); T.tip = T.tip or {}; table.insert(T.tip, t) end, Show = function() end, Hide = function() end, SetHyperlink = function() end }
UISpecialFrames, SlashCmdList = {}, {}
function GetTime() return T.now end
function GetServerTime() return 1797980000 + math.floor(T.now) end
date = os.date; time = os.time
function InCombatLockdown() return T.combat end
function GetLocale() return T.locale or "enUS" end
function GetCursorPosition() return T.cx or 0, T.cy or 0 end
function GetMoney() return T.money or 100000 end
function GetInstanceInfo() local i = T.inst; if i then return i[1], i[2], 1, "", 5, 0, false, i[3] end return "Kalimdor", "none", 0, "", 0, 0, false, 1 end
local function unit(u) return T.units[u] end
function UnitIsDead(u) local x = unit(u); return x and x.dead or false end
function UnitExists(u) return unit(u) ~= nil end
function UnitName(u) local x = unit(u); if not x then return nil end if T.hideNames then return T.secret() end return x[1] end
function UnitClass(u) local x = unit(u); if x then return x[2], x[2] end end
function UnitIsDeadOrGhost(u) local x = unit(u); return x and x.dead or false end
function UnitHealth(u) return T.secret() end
function UnitHealthMax(u) return T.secret() end
function UnitGroupRolesAssigned(u) local x = unit(u); return x and x[3] or "NONE" end
function UnitIsFeignDeath() return false end
function IsInRaid() return T.raid or false end
function IsInGroup(c) if c == 2 then return false end return T.group or T.raid or false end
function GetNumGroupMembers() local n = 0; for k in pairs(T.units) do if k:find("raid") then n = n + 1 end end return n end
function UnitIsGroupLeader() return T.leader ~= false end
function UnitIsGroupAssistant() return false end
function geterrorhandler() return function(e) T.errors[#T.errors + 1] = tostring(e) end end
function PlaySound(i, ch) T.sounds[#T.sounds + 1] = i end
T.sounds, T.spoken = {}, {}
SOUNDKIT = { RAID_WARNING = 8959, READY_CHECK = 8960, ALARM_CLOCK_WARNING_3 = 12889 }
C_VoiceChat = { SpeakText = function(v, t) if SEC[t] then t = T.reveal[t] end T.spoken[#T.spoken + 1] = t end }
RAID_CLASS_COLORS = { WARRIOR = { r = .78, g = .61, b = .43 }, MAGE = { r = .25, g = .78, b = .92 }, PRIEST = { r = 1, g = 1, b = 1 }, DRUID = { r = 1, g = .49, b = .04 }, SHAMAN = { r = 0, g = .44, b = .87 }, ROGUE = { r = 1, g = .96, b = .41 }, HUNTER = { r = .67, g = .83, b = .45 }, PALADIN = { r = .96, g = .55, b = .73 }, WARLOCK = { r = .53, g = .53, b = .93 } }
LOOT_ITEM = "%s receives loot: %s."; LOOT_ITEM_MULTIPLE = "%s receives loot: %sx%d."; LOOT_ITEM_SELF = "You receive loot: %s."; LOOT_ITEM_SELF_MULTIPLE = "You receive loot: %sx%d."
C_Timer = { After = function(s, fn) T.timers[#T.timers + 1] = { T.now + s, fn } end }
DEFAULT_CHAT_FRAME = { AddMessage = function(_, m) assert(type(m) == "string"); T.chat[#T.chat + 1] = m end }
C_ChatInfo = { InChatMessagingLockdown = function() return T.lockdown end,
  SendChatMessage = function(m, c) if T.lockdown or T.encounter then error("blocked in lockdown") end assert(#m <= 255, "message too long: " .. #m); T.sent[#T.sent + 1] = { c, m } end }
C_InstanceEncounter = { IsEncounterInProgress = function() return T.encounter end }
C_Item = { GetItemInfo = function(i) return nil end, RequestLoadItemDataByID = function() end }
C_AddOns = { LoadAddOn = function(n) if T.onLoad then T.onLoad(n) end return true end }
-- casts of enemies: every detail hidden but the bar's number, as in WoW: Forever
T.reveal, T.casts = {}, {}
function T.hide(v) if v == nil or T.open then return v end local s = T.secret(); T.reveal[s] = v; return s end
local function mirror(u) return T.casts[u] or T.alias and T.alias[u] and T.casts[T.alias[u]] end
function UnitCastingInfo(u) local c = mirror(u); if not c or c.kind ~= "cast" then return end return T.hide(c.name), T.hide(c.name), T.hide(c.icon), T.hide(1), T.hide(2), false, T.secret(), T.hide(c.lock or false), T.hide(c.id), c.bars and c.bars[u] or c.bar, 0 end
function UnitChannelInfo(u) local c = mirror(u); if not c or c.kind ~= "channel" then return end return T.hide(c.name), T.hide(c.name), T.hide(c.icon), T.hide(1), T.hide(2), false, T.hide(c.lock or false), T.hide(c.id), false, 0, c.bars and c.bars[u] or c.bar end
function UnitCastingDuration(u) if mirror(u) then return T.secret() end end
UnitChannelDuration = UnitCastingDuration
function UnitSpellTargetName(u) local c = mirror(u); return c and T.hide(c.target) end
function PlayerIsSpellTarget(u) local c = mirror(u); return c and T.hide(c.me or false) end
function UnitCanAttack(_, u) local x = T.units[u]; return x ~= nil and x.foe or false end
function UnitLevel(u) local x = T.units[u]; return x and x.lvl or 60 end
function UnitClassification(u) return "elite" end
function UnitIsBossMob(u) return u:find("^boss") ~= nil end
Enum = { LuaCurveType = { Step = 1 }, StatusBarTimerDirection = { ElapsedTime = 0, RemainingTime = 1 } }
C_CurveUtil = { CreateCurve = function() local p = {}; return { SetType = function() end, AddPoint = function(_, x, y) p[#p + 1] = { x, y } end, at = function(x) local v = 0; for _, q in ipairs(p) do if q[1] <= x then v = q[2] end end return v end } end }
function UnitHealthPercent(u, _, cv) return T.hide(cv and cv.at(T.bosshp or 1) or T.bosshp or 1) end
local barn = 0
-- a whole cast seen through several units at once: T.cast({ "boss1", "target" }, { name=, len=, id=, kind= }, cut)
-- as in the game: every unit token gets a number of its own
function T.cast(us, c, cut, during)
  c.kind = c.kind or "cast"; c.icon = c.icon or 135807; c.bars = {}
  for _, u in ipairs(us) do barn = barn + 1; c.bars[u] = barn end
  local function b(u) return not c.nobar and c.bars[u] or nil end
  if c.kind == "instant" then for _, u in ipairs(us) do T.fire("UNIT_SPELLCAST_SUCCEEDED", u, T.secret(), T.hide(c.id), b(u)) end return end
  for _, u in ipairs(us) do T.casts[u] = c end
  if c.kind == "channel" then for _, u in ipairs(us) do T.fire("UNIT_SPELLCAST_SUCCEEDED", u, T.secret(), T.hide(c.id), nil) end end
  for _, u in ipairs(us) do T.fire(c.kind == "cast" and "UNIT_SPELLCAST_START" or "UNIT_SPELLCAST_CHANNEL_START", u, T.secret(), T.hide(c.id), b(u)) end
  if during then during(c); T.step((cut or c.len) - 1) else T.step(cut or c.len) end
  for _, u in ipairs(us) do T.casts[u] = nil end
  for _, u in ipairs(us) do
    if c.kind == "channel" then T.fire("UNIT_SPELLCAST_CHANNEL_STOP", u, T.secret(), T.hide(c.id), cut and T.secret() or nil, b(u))
    elseif cut then T.fire("UNIT_SPELLCAST_INTERRUPTED", u, T.secret(), T.hide(c.id), T.secret(), b(u)); T.fire("UNIT_SPELLCAST_STOP", u, T.secret(), T.hide(c.id), b(u))
    else T.fire("UNIT_SPELLCAST_SUCCEEDED", u, T.secret(), T.hide(c.id), b(u)); T.fire("UNIT_SPELLCAST_STOP", u, T.secret(), T.hide(c.id), b(u)) end
  end
end
C_Spell = { GetSpellTexture = function(i) return SEC[i] and T.hide(1) or 1 end, GetSpellInfo = function(i) return T.cast_ms and T.cast_ms[i] and { castTime = T.cast_ms[i], name = T.spells[i] } end, GetSpellName = function(i) if SEC[i] then return T.hide(T.spells and T.spells[T.reveal[i]] or "?") end return T.spells and T.spells[i] end }
C_DamageMeter = { IsDamageMeterAvailable = function() return T.meter.on or false, "" end,
  GetAvailableCombatSessions = function() return T.meter.sessions or {} end,
  GetCombatSessionFromID = function(sid, ty)
    local s = T.meter[sid] and T.meter[sid][ty] or {}
    local src = {}
    for i, x in ipairs(s) do src[i] = { name = T.combat and T.secret() or x[1], classFilename = x[2], totalAmount = T.combat and T.secret() or x[3], isLocalPlayer = T.units.player and x[1]:match("^%S+") == T.units.player[1] or false, sourceGUID = "Player-" .. x[1], deathRecapID = x.recap or 0, deathTimeSeconds = x.t or 0, sourceCreatureID = x.cid } end
    return { combatSources = src, durationSeconds = 100 } end,
  GetCombatSessionSourceFromID = function(sid, ty, guid, cid)
    local l = T.meter[sid] and T.meter[sid].spells and T.meter[sid].spells[ty .. ":" .. tostring(cid or guid)]
    if not l then return { combatSpells = {} } end
    local o = {}
    for i, x in ipairs(l) do o[i] = { spellID = x[1], totalAmount = x[2], isAvoidable = x[3] or false, combatSpellDetails = { unitName = x[4] or "" } } end
    return { combatSpells = o } end }
-- your own line in the running fight: the amounts are hidden, whose line it is isn't
C_DamageMeter.GetCombatSessionFromType = function(s, ty)
  local v = T.live and T.live[ty]
  if not v then return { combatSources = {} } end
  return { combatSources = { { name = T.hide("Other"), classFilename = "MAGE", isLocalPlayer = false, amountPerSecond = T.hide(999), totalAmount = T.hide(9) }, { name = T.hide("Player"), classFilename = "SHAMAN", isLocalPlayer = true, amountPerSecond = T.hide(v), totalAmount = T.hide(v) } } }
end
function GetSpellBaseCooldown(id) local b = T.cool and T.cool[id]; return b and b * 1000 or 0, 1500 end
function IsPlayerSpell(id) return T.known == nil or T.known[id] == true end
C_StringUtil = { RoundToNearestString = function(v) if SEC[v] then return T.hide(tostring(math.floor(T.reveal[v] + 0.5))) end return tostring(math.floor(v + 0.5)) end }
function UnitPowerType() return T.power or 0 end
T.used = {}
C_Spell.GetSpellCooldown = function(id)
  local g = T.group_ and T.group_[id] or id
  local cd = (T.used[g] or -999) + (T.cool and T.cool[id] or 0) > T.now + 1e-6
  local gcd = (T.used.any or -999) + 1.5 > T.now + 1e-6
  return { startTime = T.hide(1), duration = T.hide(1), isActive = cd or gcd, isOnGCD = not cd and gcd, isEnabled = true }
end
C_Spell.IsSpellUsable = function(id) if T.poor then return false, true end return true, false end
local function use(id) T.used[T.group_ and T.group_[id] or id] = T.now; T.used.any = T.now; T.fire("SPELL_UPDATE_COOLDOWN") end
-- what the player casts himself: open, also in combat
function T.mine(id, len, chan)
  if chan then T.fire("UNIT_SPELLCAST_SUCCEEDED", "player", "g", id, nil); T.fire("UNIT_SPELLCAST_CHANNEL_START", "player", "g", id, 5); T.step(len); T.fire("UNIT_SPELLCAST_CHANNEL_STOP", "player", "g", id, nil, 5) return end
  if len then T.fire("UNIT_SPELLCAST_START", "player", "g", id, 5); T.step(len) end
  T.fire("UNIT_SPELLCAST_SUCCEEDED", "player", "g", id, 5)
  if len then T.fire("UNIT_SPELLCAST_STOP", "player", "g", id, 5) end
  use(id)
end
C_DeathRecap = { GetRecapEvents = function(i) return T.recaps and T.recaps[i] or {} end, GetRecapMaxHealth = function() return 10000 end }
-- ------------------------------------------------------------ driving it
function T.fire(e, ...) if e=="ENCOUNTER_START" then T.encounter=true elseif e=="ENCOUNTER_END" then T.encounter=false end for f in pairs(T.events[e] or {}) do fire(f, "OnEvent", e, ...) end end
function T.step(sec)
  local stop = T.now + sec
  while true do
    local best, bi
    for i, t in ipairs(T.timers) do if t[1] <= stop + 1e-9 and (not best or t[1] < best[1]) then best, bi = t, i end end
    if not best then break end
    table.remove(T.timers, bi); T.now = math.max(T.now, best[1])
    local ok, e = pcall(best[2]); if not ok then T.errors[#T.errors + 1] = "timer: " .. tostring(e) end
  end
  T.now = stop
  for _, f in ipairs(T.frames) do if f.__scripts.OnUpdate and vis(f) then fire(f, "OnUpdate", sec) end end
end
function T.combatOn() T.fire("PLAYER_REGEN_DISABLED"); T.combat = true end
function T.combatOff() T.combat = false; T.fire("PLAYER_REGEN_ENABLED") end
-- ------------------------------------------------------------ secure handlers: snippets run with only what the game gives them
local ALLOWH = { IsUnderMouse = 1, Show = 1, Hide = 1, ClearAllPoints = 1, GetAttribute = 1, IsShown = 1, GetWidth = 1, GetHeight = 1 }
local BASE = { UnitExists = 1, UnitIsDead = 1, IsAltKeyDown = 1, tostring = 1, tonumber = 1 }
local handles = {}
local handle
handle = function(f)
  if handles[f] then return handles[f] end
  local h = setmetatable({}, { __index = function(_, k)
    return function(_, ...)
      local c = T.combat; T.combat = false
      local a = { ... }
      local ok, r, r2 = pcall(function()
        if k == "SetAttribute" then assert(type(a[1]) == "string" and not a[1]:find("^_"), "bad attribute name"); assert(a[2] == nil or type(a[2]) ~= "table"); f:SetAttribute(a[1], a[2]) return end
        if k == "SetPoint" then assert(a[2] == "$screen" and a[3] == "BOTTOMLEFT" and type(a[4]) == "number"); f:SetPoint(a[1], UIParent, "BOTTOMLEFT", a[4], a[5]) return end
        if k == "GetFrameRef" then return handle(assert(f.__refs and f.__refs[a[1]], "no such ref")) end
        if k == "GetMousePosition" then local l, b, w, h = T.rect(f); local e = f:GetEffectiveScale(); local x, y = (T.cx or 0) / e - l, (T.cy or 0) / e - b; if x < 0 or x > w or y < 0 or y > h then return nil end return x / w, y / h end
        if k == "SetBindingClick" then assert(type(a[2]) == "string" and type(a[3]) == "string"); T.setbind(f, a[2], a[3], a[4]) return end
        if k == "ClearBinding" then assert(type(a[1]) == "string"); T.clearbind(f, a[1]) return end
        if k == "RegisterAutoHide" then f.__auto = a[1] return end
        if k == "UnregisterAutoHide" then f.__auto = nil return end
        if k == "IsUnderMouse" then return X.IsUnderMouse(f) end
        assert(ALLOWH[k], "restricted frames have no " .. tostring(k)); return f[k](f, unpack(a))
      end)
      T.combat = c
      if not ok then error(r, 0) end
      return r, r2
    end
  end })
  handles[f] = h
  return h
end
local function snippet(header, self, body, args, ...)
  assert(not body:find("[{}]") and not body:find("function"), "snippets have no tables or functions")
  local fn = assert(loadstring("local self," .. args .. " = ... " .. body))
  local env = setmetatable({ owner = handle(header) }, { __index = function(_, k) if BASE[k] then return _G[k] end error("restricted: no global " .. tostring(k)) end })
  setfenv(fn, env)
  return fn(handle(self), ...)
end
function SecureHandlerWrapScript(f, script, header, pre, post)
  if T.combat then T.blocked[#T.blocked + 1] = "WrapScript" error("blocked") end
  assert(script == "OnClick" and f.__secure and header.__secure and type(pre) == "string")
  f.__wrap = { header, pre, post }
end
local binds = {}
function ClearOverrideBindings(o) if T.combat then T.blocked[#T.blocked + 1] = "ClearOverrideBindings" end for k, v in pairs(binds) do if v[1] == o then binds[k] = nil end end end
function SetOverrideBindingClick(o, prio, key, name, button) if T.combat then T.blocked[#T.blocked + 1] = "SetOverrideBindingClick" end assert(_G[name], "no such button") binds[key] = { o, _G[name], button } end
function T.setbind(o, key, name, button) binds[key] = { o, assert(_G[name], "no such button"), button } end
function T.clearbind(o, key) if binds[key] and binds[key][1] == o then binds[key] = nil end end
function SecureHandlerSetFrameRef(f, l, r) assert(f.__secure and r.__secure); if T.combat then T.blocked[#T.blocked + 1] = "SetFrameRef" end f.__refs = f.__refs or {}; f.__refs[l] = r end
local drivers = {}
local function drive(d)
  local m = d[3]:match("^%[mod:(%a+)%] 1; 0$"); assert(m, "driver text")
  local v = ((m == "alt" and T.alt or m == "ctrl" and T.ctrl) and 1 or 0)
  if d[1].__attr["state-" .. d[2]] ~= v then
    d[1].__attr["state-" .. d[2]] = v
    local body = d[1].__attr["_onstate-" .. d[2]]
    if body then local ok, e = xpcall(function() snippet(d[1], d[1], body, "stateid,newstate", d[2], v) end, debug.traceback); if not ok then T.errors[#T.errors + 1] = "state: " .. tostring(e) end end
  end
end
function RegisterStateDriver(f, state, values) if T.combat then T.blocked[#T.blocked + 1] = "RegisterStateDriver" end local d = { f, state, values }; drivers[#drivers + 1] = d; drive(d) end
function T.mod(alt, ctrl) T.alt, T.ctrl = alt, ctrl; T.fire("MODIFIER_STATE_CHANGED"); for _, d in ipairs(drivers) do drive(d) end end
-- a click with the cursor at a place on the screen: a wheel's button over everything gets it
function T.at(x, y, mouse)
  T.cx, T.cy = x, y
  for _, f in ipairs(T.frames) do if f.__scripts.OnUpdate and vis(f) then fire(f, "OnUpdate", 0.02) end end
  if mouse == false then return end
  for _, n in ipairs({ "LeaderLockboxMarkCatch", "LeaderLockboxWorldCatch" }) do local f = _G[n]; if f and vis(f) then if not T.leak then T.secureClick(f, mouse or "LeftButton", true) end return T.secureClick(f, mouse or "LeftButton", false) end end
  return "world"
end
-- T.world = { name -> { dead = , harm = } } around the player: macro lines are really carried out. T.taint = the addon that
-- has written SlashCmdList: every line that isn't secure is refused, as the game does
local SECURELINE = { ["/cleartarget"] = 1, ["/targetexact"] = 1, ["/click"] = 1, ["/targetlasttarget"] = 1, ["/target"] = 1, ["/stopspelltarget"] = 1, ["/cwm"] = 1, ["/wm"] = 1 }
function T.runMacro(m)
  for line in m:gmatch("[^\n]+") do
    local cmd, rest = line:match("^(/%S+)%s*(.*)$")
    if T.taint and not SECURELINE[cmd] then T.fire("ADDON_ACTION_FORBIDDEN", T.taint, "UNKNOWN()"); return end
    local x = T.tgt and T.world[T.tgt]
    local pass, any, words = false, false, rest:gsub("%b[]", "")
    for c in rest:gmatch("%[(.-)%]") do
      any = true
      local all = true
      for w in c:gmatch("[^,]+") do
        local v
        if w == "harm" then v = x and x.harm ~= false elseif w == "nodead" then v = not (x and x.dead) elseif w == "dead" then v = x and x.dead elseif w == "noexists" then v = not x else error("condition " .. w) end
        if not v then all = false end
      end
      if all then pass = true end
    end
    if not any then pass = true end
    words = words:match("^%s*(.-)%s*$")
    if pass then
      if cmd == "/cleartarget" then if T.tgt then T.last = T.tgt end T.tgt = nil
      elseif cmd == "/targetexact" then if T.world[words] then if T.tgt then T.last = T.tgt end T.tgt = words end
      elseif cmd == "/targetlasttarget" then T.tgt, T.last = T.last, T.tgt
      elseif cmd == "/click" then local n, b = words:match("^(%S+)%s*(%S*)"); assert(_G[n] and _G[n].__secure, "no such button " .. n); T.secureClick(_G[n], b ~= "" and b or "LeftButton", false); if T.tgt then T.world[T.tgt].mark = _G[n].__attr.marker end
      else T.said = line end
    end
  end
end
function T.secureClick(hit, mouse, down)
  local function body()
    local button = mouse
    fire(hit, "PreClick", mouse, down)
    local message
    if hit.__wrap then
      local ok, nb, msg = xpcall(function() return snippet(hit.__wrap[1], hit, hit.__wrap[2], "button,down", mouse, down) end, debug.traceback)
      if not ok then T.errors[#T.errors + 1] = "snippet: " .. tostring(nb) return end
      if nb == false then fire(hit, "PostClick", mouse, down) return end
      message = msg; if nb then button = nb end
    end
    local did
    local n = button == "LeftButton" and "1" or button == "RightButton" and "2" or "-" .. button
    if (hit.__attr.useOnKeyDown and true or false) == down then
      local ty = hit.__attr["*type" .. n]
      if ty == "macro" then
        local m = hit.__attr["*macrotext" .. n]; assert(#m <= 255, "macro too long " .. #m)
        if T.encounter and (m:find("^/raid") or m:find("^/p ") or m:find("^/rw")) then did = "BLOCKED" else did = "macro:" .. m end
        if T.world then T.runMacro(m) end
        if m:find("/target %[@mouseover%]") then T.units.target = T.units.mouseover; T.fire("PLAYER_TARGET_CHANGED") end
      elseif ty == "target" then did = "target:" .. tostring(hit.__attr.unit); T.units.target = T.units[hit.__attr.unit]
      elseif ty then did = ty .. ":" .. tostring(hit.__attr.marker) .. ":" .. tostring(hit.__attr["*action" .. n]) end
    end
    T.did = did; T.log = T.log or {}; if did then T.log[#T.log + 1] = did end
    if hit.__wrap and hit.__wrap[3] and message ~= nil then
      local ok, e = xpcall(function() snippet(hit.__wrap[1], hit, hit.__wrap[3], "message,button,down", message, button, down) end, debug.traceback)
      if not ok then T.errors[#T.errors + 1] = "snippet: " .. tostring(e) end
    end
    return did
  end
  local did = body()
  fire(hit, "OnClick", mouse, down)              -- (hooks)
  fire(hit, "PostClick", mouse, down)
  return did
end
-- a bound key or mouse button over the world: down, then up
function T.key(key)
  local b = binds[key]
  if not b then return "unbound" end
  local reg = table.concat(b[2].__clicks or {}, ",")
  local did
  if reg:find("AnyDown") then did = T.secureClick(b[2], b[3], true) end
  if reg:find("AnyUp") then did = T.secureClick(b[2], b[3], false) end
  return did
end
function IsAltKeyDown() return T.alt or false end
function IsControlKeyDown() return T.ctrl or false end
-- a real click at a widget: the topmost secure overlay on that spot gets it, else the widget itself
function T.press(v, mouse)
  mouse = mouse or "LeftButton"
  assert(vis(v), "clicked something hidden: " .. tostring(v.fs and v.fs.__text))
  local l, b, w, h = T.rect(v); local k = v:GetEffectiveScale(); local x, y = (l + w / 2) * k, (b + h / 2) * k
  local hit = v
  for _, s in ipairs(T.secureFrames or {}) do
    if vis(s) and (STRATA[s:GetFrameStrata()] or 3) >= (STRATA[v:GetFrameStrata()] or 3) then local sl, sb, sw, sh = T.rect(s); if sl and x > sl and x < sl + sw and y > sb and y < sb + sh then hit = s end end
  end
  if hit.__secure then return "secure", T.secureClick(hit, mouse, false) end
  T.did = nil
  fire(hit, "OnClick", mouse, false)
  return "plain"
end
-- what is on screen, back to front
local STR = { BACKGROUND = 1, LOW = 2, MEDIUM = 3, HIGH = 4, DIALOG = 5, TOOLTIP = 6 }
local LAY = { BACKGROUND = 1, BORDER = 2, ARTWORK = 3, OVERLAY = 4, HIGHLIGHT = 5 }
function T.draw(emit, only)
  local list = {}
  local function walk(f, alpha, clip)
    if not f.__shown then return end
    alpha = alpha * f.__alpha
    if f.__kind == "ScrollFrame" then local l, b, w, h = T.rect(f); local k = f:GetEffectiveScale(); clip = l and { l * k, b * k, w * k, h * k } or clip end
    if f.__kind == "StatusBar" and f.__barcol and not SEC[f.__val] then
      if not f.__fill then f.__fill = region("Texture", nil); f.__fill.__parent = f; f.__fill.__layer = "BORDER"; f.__fill.__pts = { { "BOTTOMLEFT", f, "BOTTOMLEFT", 0, 0 } } end
      local t = f.__fill; t.__col = f.__barcol; t.__w, t.__h = (f:GetWidth() or 0) * math.max(0, math.min(1, (f.__val or 0) / (f.__max or 1))), f:GetHeight()
      list[#list + 1] = { t, alpha, clip, STR[f:GetFrameStrata()] or 3, T.reallevel(f), LAY.BORDER, 0, t.__id }
    end
    if f.__kind == "EditBox" and (f.__text or "") ~= "" then
      if not f.__fs then f.__fs = region("FontString", nil); f.__fs.__parent = f; f.__fs.__layer = "ARTWORK"; f.__fs.__pts = { { "LEFT", f, "LEFT", 6, 0 } } end
      f.__fs.__text, f.__fs.__font, f.__fs.__tc = f.__text, f.__font or 12, f.__tc
      list[#list + 1] = { f.__fs, alpha, clip, STR[f:GetFrameStrata()] or 3, T.reallevel(f), LAY.ARTWORK, 0, f.__fs.__id }
    end
    for _, r in ipairs(f.__kids) do
      if r.__frame then walk(r, alpha, clip)
      elseif r.__shown and r.__layer ~= "HIGHLIGHT" then list[#list + 1] = { r, alpha * r.__alpha, clip, STR[f:GetFrameStrata()] or 3, T.reallevel(f), LAY[r.__layer] or 3, r.__sub or 0, r.__id } end
    end
  end
  walk(only or UIParent, 1, nil)
  table.sort(list, function(a, b) for i = 4, 8 do if a[i] ~= b[i] then return a[i] < b[i] end end return false end)
  for _, e in ipairs(list) do
    local r = e[1]; local k = r:GetEffectiveScale()
    local c = e[3] or { 0, 0, 1600, 900 }
    if r.__kind == "Line" then
      local function pt(p) local l, b, w, h = T.rect(p[2]); return (l + w * FX[p[1]] + p[3]) * k, (b + h * FY[p[1]] + p[4]) * k end
      local x1, y1 = pt(r.__a); local x2, y2 = pt(r.__b)
      emit("line", x1, y1, x2, y2, c, e[2], r.__col, (r.__thick or 1) * k)
    else
      local l, b, w, h = T.rect(r)
      if l then
        if r.__kind == "Texture" and (r.__tex or r.__col) then emit("tex", l * k, b * k, w * k, h * k, c, e[2], r.__col or r.__vc or { 1, 1, 1, 1 }, r.__col and "" or SEC[r.__tex] and "icon" or tostring(r.__tex), r.__rot or 0, r.__tc4, r.__grad and { r.__grad[1].r, r.__grad[1].g, r.__grad[1].b, r.__grad[2].r, r.__grad[2].g, r.__grad[2].b })
        elseif r.__kind == "FontString" and (r.__text or "") ~= "" then emit("text", l * k, b * k, w * k, h * k, c, e[2], r.__tc or { 1, 1, 1 }, r.__text, (r.__font or 12) * k, r.__jh or "CENTER", r.__jv or "MIDDLE", r.__nowrap and 1 or 0, (r.__spacing or 0) * k, r.__bold and 1 or 0) end
      end
    end
  end
end
