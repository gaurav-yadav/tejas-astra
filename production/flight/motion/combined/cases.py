"""Review-only combinations of poses already in the selected file.
Never save a scene containing these overrides. No control laws are implied.
"""
import bpy,math

# Each entry describes a fixed review camera and the three pose sources.
# The latter are the aircraft frame, the trailing-edge frame and the brake frame.
CASES={
 'port': (73,373,601,(-.349,1,.18),(-.27,0,2.135),14.67,True),
 'right':(73,421,601,(-.349,-1,.18),(-.27,0,2.135),14.67,True),
 'wheel':(157,421,589,(1,-.38,.118),(-1.62,-.965,2.23),10.64,True),
 'turn':(181,373,641,(1,.38,.118),(-1.62,.965,2.23),10.64,True),
 'rise':(205,373,601,(-1,.71,.09),(-.55,-.46,1.844),12.08,True),
 'tuck':(289,421,601,(.375,1,-.55),(-.03,-.22,1.445),14.43,False),
 'keel':(306,373,641,(0,0,-1),(.14,0,1.32),15.81,False),
 'unfold':(517,373,601,(-.442,-1,-.563),(-.061,-.27,2.57),13.93,False),
 'lamp':(565,421,601,(.41,-1,.247),(.25,0,2.35),14.54,True),
 'cross':(589,373,589,(-1,-.82,.435),(-.584,.57,1.858),12.607,True),
 'landing':(601,421,601,(-1,.91,.24),(-.68,-.51,1.72),12.15,True),
 'plan':(601,373,601,(0,0,1),(.14,0,1.18),15.81,False),
 'rear':(625,421,625,(-1,.052,.075),(-1.08,0,2.099),10.233,True)}
EDGE=['CTRL_TJ_'+k for k in ['InnerEdge_L','OuterEdge_L','InnerEdge_R','OuterEdge_R','FinRear']]
PANEL=['SM_TJ_AirBrake_'+d for d in 'LR']

class Settings:
    def __init__(self):
        self.scene=s=bpy.context.scene
        self.objects=[s.objects[n]for n in EDGE+PANEL]
        self.values={}
        for f in sorted({f for spec in CASES.values() for f in spec[:3]}):
            s.frame_set(f)
            self.values[f]=[o.rotation_euler.x for o in self.objects]
        s.frame_set(1)
        for o in self.objects:
            assert o.animation_data and o.animation_data.action and not o.animation_data.drivers
            o.animation_data_clear()
    def apply(self,name,mixed):
        f,e,b=CASES[name][:3]
        self.scene.frame_set(f)
        self.want=(self.values[e][:5]+self.values[b][5:])if mixed else self.values[f]
        for o,v in zip(self.objects,self.want):o.rotation_euler.x=v
        bpy.context.view_layer.update()
        self.check()
    def check(self):
        deps=bpy.context.evaluated_depsgraph_get()
        d=[]
        for o,v in zip(self.objects,self.want):
            sample=o.evaluated_get(deps)
            assert not o.animation_data and abs(sample.rotation_euler.x-v)<1.e-5
            assert abs(sample.matrix_basis.to_euler().x-v)<1.e-5,(o.name,v)
            d.append(round(math.degrees(sample.rotation_euler.x),5))
        return d
