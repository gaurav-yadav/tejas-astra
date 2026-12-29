dofile(LockOn_Options.common_script_path.."elements_defs.lua")
SetScale(METERS)
local path=LockOn_Options.script_path
local id=assert(P7PAGE)
local uid=0
local function base(kind,x,y)
 uid=uid+1
 local e=CreateElement(kind)
 e.name=id.."_"..uid
 e.init_pos={x/1000,y/1000,0}
 e.additive_alpha=false
 return e
end
local mint={151,255,198,255}
local mark={93,203,157,255}
local white={204,250,230,255}
local amber={255,202,107,255}
local fonts={}
for _,c in ipairs({mint,mark,white,amber}) do fonts[c]=MakeFont({class="ceUITTF",ttf="PTM75F.ttf",size=20},c) end
local function txt(x,y,size,str,c,key,show,lo,hi)
 local e=base("ceStringPoly",x,y)
 e.material=fonts[c or mint]
 e.alignment="CenterCenter"
 e.stringdefs={size*.001,size*.00072,0,0}
 local pars,ctrl={},{}
 if key then
  e.formats={str}
  pars={key,key.."_VALID"}
  ctrl={{"text_using_parameter",0,0},{"parameter_in_range",1,.9,1.1}}
 else e.value=str end
 if show then
  ctrl[#ctrl+1]={"parameter_in_range",#pars,lo,hi}
  pars[#pars+1]=show
 end
 if #pars>0 then e.element_params=pars;e.controllers=ctrl end
 Add(e)
 if key then txt(x,y,size,"---",amber,nil,key.."_VALID",-.1,.1) end
end
local function value(x,y,size,fmt,key)
 txt(x,y,size,fmt,white,"TEJAS_"..key)
end

local function ink(c) return MakeMaterial(nil,c) end
local blue=ink({32,140,214,255})
local brown=ink({161,80,38,255})
local line=ink({107,241,169,255})
local pale=ink({220,255,235,255})
local function box(x,y,w,h,m,parent,key,lo,hi)
 local a,b=w*.0005,h*.0005
 local e=base("ceMeshPoly",x,y)
 e.material=m
 e.vertices={{-a,b},{a,b},{a,-b},{-a,-b}}
 e.indices={0,1,2,0,2,3}
 if parent then e.parent_element=parent.name end
 if key then e.element_params={key};e.controllers={{"parameter_in_range",0,lo,hi}} end
 Add(e)
end
local function pivot(x,y,key,k)
 local e=base("ceSimple",x,y)
 e.element_params={key,(key=="TEJAS_CLIMB_MARK" and "TEJAS_VERTICAL_SPEED_FPM_VALID" or key.."_VALID")}
 e.controllers={{"rotate_using_parameter",0,k},{"parameter_in_range",1,.9,1.1}}
 Add(e)
 return e
end
local function dial(x,y,r,n,parent)
 for j=0,n-1 do
  local a=j*math.pi*2/n
  local s=j%3==0 and 1.5 or .8
  box(x+r*math.sin(a),y+r*math.cos(a),s,s,line,parent)
 end
end

local function horizon(x,y,r)
 local p=pivot(x,y,"TEJAS_BANK_DEG",math.pi/180)
 local step=r/18
 for i=-18,17 do
  local f=(i+.5)/18
  local w=2*r*math.sqrt(1-f*f)
  local cut=-f*35
  box(0,f*r,w,step+.12,blue,p,"TEJAS_PITCH_DEG",cut,91)
  box(0,f*r,w,step+.12,brown,p,"TEJAS_PITCH_DEG",-91,cut)
 end
 for i=-2,2 do
  box(0,i*r*.29,i==0 and r*1.05 or r*.38,.45,pale,p)
 end
 box(x-r*.62,y,r*.46,.8,pale)
 box(x+r*.62,y,r*.46,.8,pale)
 box(x,y,1.5,1.5,pale)
end
local function header(str)
 txt(0,46,4.7,"LUM   TEST   VIEW   PAGE   OPT",mark)
 txt(0,36,6,str,mint)
 box(0,41,87,.38,line)
 box(0,-41,87,.38,line)
 txt(0,-46,4.7,"LOW    MED    HIGH    DAY",mark)
end

if id=="flight" then
 header("FLIGHT")
 horizon(0,10,18)
 txt(-35,12,5,"PIT",mark)
 value(-35,5,6,"%+.0f","PITCH_DEG")
 txt(35,12,5,"BNK",mark)
 value(35,5,6,"%+.0f","BANK_DEG")
 box(0,-13,84,.5,line)
 txt(-23,-20,6,"IAS KT")
 txt(22,-20,6,"BARO FT")
 value(-23,-32,11,"%.0f","IAS_KT")
 value(22,-32,11,"%.0f","BARO_FT")
 local cfg=dofile(path.."display_config.lua")
 txt(0,-6,6,"DISPLAY TEST",amber,nil,cfg.test_parameter,.9,1.1)
elseif id=="att" then
 horizon(0,-1,18)
 value(0,22,6,"%03.0f","MAGNETIC_HEADING_DEG")
elseif id=="heading" then
 header("HEADING / GEAR")
 local p=pivot(-20,0,"TEJAS_MAGNETIC_HEADING_DEG",math.pi/180)
 dial(0,0,20,36,p)
 box(0,16,1.4,5,pale,p)
 txt(-20,24,5,"MAG",mark)
 value(-20,0,10,"%03.0f","MAGNETIC_HEADING_DEG")
 for _,leg in ipairs({{5,"LEFT",26},{0,"NOSE",10},{3,"RIGHT",-6}}) do
  txt(25,leg[3],5,leg[2],mark)
  for i,str in ipairs({"---","UP","DOWN","MOV"}) do
   txt(25,leg[3]-7,7.2,str,i==3 and mint or i==2 and white or amber,nil,"TEJAS_LEG_"..leg[1],i-1.1,i-.9)
  end
 end

elseif id=="engine" then
 header("VERTICAL / ENG")
 for j=-4,4 do
  local a=j*math.pi/8
  box(-26+17*math.cos(a),10+17*math.sin(a),1.3,1.3,line)
 end
 local p=pivot(-26,10,"TEJAS_CLIMB_MARK",math.pi/8)
 box(8,0,16,.85,pale,p)
 txt(-35,26,4.7,"+2",mark)
 txt(-35,-6,4.7,"-2",mark)
 txt(21,25,5,"VS FT/MIN")
 value(21,14,8,"%+.0f","VERTICAL_SPEED_FPM")
 value(21,0,6,"RH %.0f FT","RADAR_HEIGHT_FT")
 box(0,-13,84,.5,line)
 txt(-22,-20,6,"RPM %")
 txt(22,-20,6,"FUEL KG")
 value(-22,-32,11,"%.0f","ENGINE_RPM_PCT")
 value(22,-32,11,"%.0f","FUEL_KG")
elseif id=="fuel" then
 txt(0,21,5,"RPM     FUEL",mark)
 for i=0,10 do
  box(-20,-20+i*3.4,4,2.5,line,nil,"TEJAS_ENGINE_RPM_PCT",i*10-.1,130)
  box(-13,-20+i*3.4,4,2.5,line,nil,"TEJAS_FUEL_KG",i*240-.1,9999)
 end
 value(9,10,8,"%.0f %%","ENGINE_RPM_PCT")
 value(9,-5,8,"%.0f","FUEL_KG")
 txt(9,-15,5,"KG",mark)

elseif id=="control" then
 txt(0,23,5.5,"DISPLAY   1/1")
 for j,label in ipairs({"FLIGHT","HEADING","ENGINE","STANDBY"}) do
  txt(-6,22-j*9,5.6,j.." "..label)
  local signal=({"IAS_KT","MAGNETIC_HEADING_DEG","ENGINE_RPM_PCT","PITCH_DEG"})[j]
  local valid="TEJAS_"..signal.."_VALID"
  txt(19,22-j*9,5.5,"ON",mark,nil,valid,.9,1.1)
  txt(19,22-j*9,5.5,"--",amber,nil,valid,-.1,.1)
 end
 txt(0,-23,5,"FLIGHT DATA",mark)
end
