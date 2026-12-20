"""Local visual fastener studies. Radius, head profile and recess are art choices."""
from math import pi, cos, sin, asin
from hardware import disc
from surface import Finish, plain

def turned_metal(name,base,warm,rough=.39,metal=.84):
    f=Finish(name)
    marks=f.noise(4190,2.64,label='Fine grain')
    worn=f.noise(775,3.38,label='Oxide islands')
    flake=f.mul(f.wear,f.ramp(worn,-.541,1.47,clamp=True))
    tint=f.lerp(f.mul(flake,.69),base,warm)
    tint=f.lerp(f.ramp(marks,.0,.36),tint,base)
    roughness=f.add(f.ramp(marks,rough-.084,rough+.09),f.mul(flake,.093))
    return f.finish(tint,roughness,metal,f.relief(marks,.243,.000019),.487)

def slot_head(part,place,levels,half,skin,well,arc_count=36):
    """Connect two cylindrical segments above a recessed floor. No floating decal.
    At the floor the line of the slot splits the head into two semicircular ends.
    """
    def arcs(radius,z,h):
        angle=asin(h/radius)
        loop=[]
        for side in (0,pi):
            for i in range(arc_count+1):
                a=angle+side+(pi-2*angle)*i/arc_count
                loop.append(part.pt(place(radius*cos(a),radius*sin(a),z)))
        return loop
    size=arc_count+1
    prev=None
    cut=False
    for radius,z,k,material in levels:
        loop=arcs(radius,z,half*abs(k))
        if prev is None:
            part.face(loop[::-1],skin,False)
        elif not cut:
            part.join(prev,loop,material)
        else:
            for i in (0,size):
                for j in range(i,i+arc_count):
                    part.face((prev[j],prev[j+1],loop[j+1],loop[j]),material)
                l=i+arc_count
                part.face((prev[l],prev[i],loop[i],loop[l]),well if k<=1 else material,False)
        if k>0 and not cut:
            part.face((loop[0],loop[arc_count],loop[size],loop[-1]),well,False)
            cut=True
        prev=loop
    assert cut
    part.face(loop[:size],skin,False)
    part.face(loop[size:],skin,False)

def large_slot(part,place,alloy,rub,dark):
    oxide=plain('Black oxide recess',(.019,.021,.024),.571,.34)
    part.turned(place,[
        (4.02,35.03,dark),(4.11,35.496,dark),(4.069,35.592,dark),(3.894,35.649,dark),
        (3.642,35.649,dark),(3.56,35.622,dark),(3.38,35.592,dark),
        (3.312,35.606,alloy),(3.224,35.712,alloy),(3.158,35.745,alloy),
        (3.003,35.763,alloy),(2.99,35.703,oxide),(2.82,35.697,dark)])
    slot_head(part,place,[
        (2.758,35.619,-1,oxide),(2.889,35.786,-1,alloy),(2.925,35.905,-1,alloy),
        (2.925,36.207,1.,alloy),(2.916,36.654,1.,alloy),(2.877,36.79,1.,alloy),
        (2.793,36.926,1.,rub),(2.669,37.019,1.079,rub),(2.441,37.083,1.172,alloy),
        (2.195,37.111,1.185,alloy),(1.821,37.117,1.185,alloy)],.327,alloy,oxide)

def small_socket(part,place,alloy,rub,dark):
    """Discreet secondary dark socket with a light-catching inset."""
    ring=plain('Inset plating',(.089,.101,.113),.41,.52)
    part.turned(place,[
        (2.575,25.862,dark),(2.585,26.21,dark),(2.475,26.344,dark),
        (2.265,26.377,ring),(2.188,26.311,dark),(1.702,26.299,dark)])
    loops=[(disc(r,48),h,m) for r,h,m in [
        (2.062,26.103,dark),(2.067,26.53,ring),(2.046,26.602,ring),(1.997,26.672,alloy),
        (1.901,26.701,rub),(1.763,26.703,alloy),(1.121,26.703,alloy),
        (.999,26.655,ring)]]
    for radius,z,m in [(.868,26.564,ring),(.764,26.405,dark),(.71,26.381,dark)]:
        path=disc(radius,6,.114)
        xy=[]
        for a,b in zip(path,path[1:]+path[:1]):
            xy.extend([(a[0]+(b[0]-a[0])*j/8,a[1]+(b[1]-a[1])*j/8) for j in range(8)])
        loops.append((xy,z,m))
    part.loft(place,loops)
