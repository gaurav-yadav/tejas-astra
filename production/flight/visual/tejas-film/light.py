"""The lamps and world exist only in the background renderer."""
import bpy
from math import radians, sin
from mathutils import Quaternion,Vector as V
from cut import ramp, mix, INSIDE, UP
from hardware import panel, key, scene as sc, root
import backlight

def aim(at,point,roll=0):
    return (V(point)-V(at)).to_track_quat('-Z','Y') @ Quaternion((0,0,1),radians(roll))

def axes(place):
    x=(place(1,0,0)-place(0,0,0)).normalized()
    n=x.cross(place(0,1,0)-place(0,0,0)).normalized()
    return x,n.cross(x),n

class Stage:
    def __init__(self,folder):
        for ob in sc.objects:
            if ob.type=='LIGHT':
                ob.hide_render=True
        sc.objects['Studio • matte sweep'].hide_render=True
        bpy.data.collections['Review • Horizon and fill'].hide_render=True
        bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair'].exclude=True
        self.folder=folder
        self.lamps=[]
        self.sets={}
        self.art=backlight.lighting().nodes
        self.world=bpy.data.worlds.new('First light')
        self.world.use_nodes=True
        sc.world=self.world
        self.sky=self.world.node_tree.nodes.get('Background')
        self.sky.inputs[0].default_value=(.009,.019,.043,1.)
        self.sky.inputs[1].default_value=.38
        self.environment=None

    def lamp(self,tag,shape,at,t,power,col,roll=0,parent=None):
        l=bpy.data.lights.new(tag,shape)
        l.energy=power
        l.color=col
        o=bpy.data.objects.new(tag,l)
        sc.collection.objects.link(o)
        o.parent=parent
        o.location=at
        o.rotation_mode='QUATERNION'
        o.rotation_quaternion=aim(at,t,roll)
        self.lamps.append(o)
        return o

    def box(self,t,at,w,h,power,col,roll=0,parent=root):
        ob=self.lamp('Bounce','AREA',at,t,power,col,roll,parent)
        ob.data.shape='RECTANGLE'
        ob.data.size=w
        ob.data.size_y=h
        return ob

    def close_light(self,name):
        if name=='eye':
            t=V((3.34,0.,2.433))
            self.box(t,V((3.124,.209,2.723)),.214,.229,.984,(.507,.721,1.),-23)
            self.box(t,V((3.046,-.168,2.559)),.192,.241,.576,(.42,.72,.935),17)
            self.box(t,V((3.184,-.322,2.791)),.119,.147,1.94,(1.,.648,.352),-12)
            return
        if name=='insert':
            basis=key
            t=key(-42,-11,24)
            m=1.
        elif name=='test':
            basis=key
            t=key(12,-67,24)
            m=1.14
        else:
            basis=panel
            t=panel(-150,-5,31)
            m=1.78
        u,v,n=axes(basis)
        def card(x,y,z,w,h,e,col,a=0):
            self.box(t,t+(u*x+v*y+n*z)*m,w*m,h*m,e*m*m,col,a)
        amber=(1.,.546,.238)
        blue=(.36,.669,1.)
        card(-.099,.080,.045,.102,.037,.167,blue,-19)
        card(.088,.025,.053,.039,.107,.093,amber,13)
        card(.051,.123,.013,.132,.011,.086,(.617,.833,1.),4)
        card(-.029,-.061,.129,.094,.097,.033,(.794,.859,1.),-9)
        card(-.071,.008,.129,.037,.017,.042,(.495,.821,1.),-24)
        if name=='horizon':
            self.box(t,t-u*.103+v*.016+n*.181,.026,.126,.103,(.593,.784,1.),-36)

    def prepare(self,name):
        for o in self.lamps:
            lamp=o.data
            bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.lights.remove(lamp)
        self.lamps.clear()
        self.hot=None
        self.name=name
        if name in INSIDE:
            self.close_light(name)
        sc.view_settings.exposure={'insert':-.50, 'test':-.48, 'horizon':-.31,'eye':-.32}.get(name,-.36)
        self.initial=[l.data.energy for l in self.lamps]
        if name in INSIDE-{'eye'}:
            sc.world=self.world
        else:
            from airfield import stage
            stage(self,name)

    def levels(self,u):
        name=self.name
        # The six groups are the editable H01 artwork. The timed cue is made for this film.
        power=1.
        if name=='insert':
            a=ramp(.114,.205,u)
            b=ramp(.293,.395,u)
            c=ramp(.565,.725,u)
            level=(.017+a*.97,.009+b*.381,.015+c*.718,.01+c*.385,.29*b,0.)
            power=.18+.49*ramp(.00,.94,u)
        elif name=='test':
            level=(.987,.39,.733,.385,.29,1.34*(ramp(.20,.26,u)-ramp(.606,.69,u)))
            power=.70
        elif name=='horizon':
            k=ramp(.07,.47,u)
            level=(.98,.39,.744,.37+.459*k,.27,0.)
            power=.71+.22*k
        elif name=='eye':
            k=ramp(.06,.92,u)
            level=(.943-.334*k,.312-.199*k,.786,.823,.193-.119*k,0.)
            power=.337+.693*k
        else:
            level=backlight.looks['day']
        if self.hot is not None:
            scale=.198+1.78*ramp(.08,.93,u) if name=='jetpipe' else (1.04 if name=='rotate' else .854)
            if name in ('edges','delta','pass'):
                scale=.079 if name in ('edges','delta') else .106
            self.flow.default_value=3.72*u
            self.hot.data.energy=.396*scale*(1.+.033*sin(43.*u)+.016*sin(17.*u))
            self.ember.default_value=scale**1.13*.843*(1.+.024*sin(52.*u)+.027*sin(23.*u))
            if name in ('jetpipe','rotate'):
                self.wind.default_value=u*(26. if name=='jetpipe' else 54.)
                self.intensity.default_value=(.109+.196*scale if name=='jetpipe' else .783)
        elif hasattr(self,'ember'):
            self.ember.default_value=0.
        for ch,v in zip(backlight.channels,level):
            self.art[ch].outputs[0].default_value=v
        if name in INSIDE:
            for lamp,e in zip(self.lamps,self.initial):
                if lamp.parent==root:
                    lamp.data.energy=e*power
