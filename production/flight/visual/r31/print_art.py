"""Original game-art lettering for the small shoulder patch. Draw two
separate faces. No photograph is sampled. A row starts at the TOP of
the sticker, even though Blender's image coordinates start at the bottom."""
import bpy
import numpy as np
NAME='TJ • V31 • Seat cheek'
UV='Seat side print'
MAT='M_TJ_V31_SeatCheek'
def draw():
    assert NAME not in bpy.data.images
    # Paint connected strokes to hold the diagonal joins at oblique angles.
    glyphs={
      'D':[[(7,6),(35,6),(48,18),(48,46),(35,58),(7,58),(7,6)]],
      'A':[[(5,58),(24,6),(31,6),(50,58)],[(13,40),(42,40)]],
      'N':[[(7,58),(7,6),(48,58),(48,6)]],
      'G':[[(48,14),(39,6),(16,6),(7,16),(7,48),(16,58),(48,58),(48,35),(29,35)]],
      'E':[[(48,6),(7,6),(7,58),(48,58)],[(7,31),(40,31)]],
      'R':[[(7,58),(7,6),(38,6),(48,15),(48,25),(38,34),(7,34)],[(28,34),(48,58)]]}
    gy,gx=np.mgrid[:65,:56]
    def mask(letter):
        distance=np.full((65,56),1000.)
        for stroke in glyphs[letter]:
            for (x,y),(u,v) in zip(stroke,stroke[1:]):
                a,b=u-x,v-y
                t=np.clip(((gx-x)*a+(gy-y)*b)/(a*a+b*b),0,1)
                distance=np.minimum(distance,np.hypot(gx-x-a*t,gy-y-b*t))
        return np.clip(6.55-distance,0.,1.)[:,:,None]
    w,h=512,704
    pixels=np.ones((h,w,4),np.float32)
    # Non-colour storage, explicit linear pigment values in the image.
    def rgb(text):
        x=np.fromiter((int(text[i:i+2],16)/255 for i in range(0,6,2)),dtype=float)
        return np.where(x>.04045,((x+.055)/1.055)**2.4,x/12.92)
    for half in (0,1):
        art=pixels[::-1,256*half:256*(half+1),:3]
        art[:]=rgb('272d32')
        def box(x,y,w,h,c):art[y:y+h,x:x+w]=rgb(c)
        # The red field, pale letters and diagonal band are repeatable cues.
        # No serial, pin labels or other unreadable microtype are guessed.
        box(45,74,166,556,'7a2d2e')
        box(49,78,158,548,'a43536')
        box(54,84,148,2,'c76755')
        box(54,615,148,3,'c96a5c')
        x=59 if half==0 else 137
        for row,ch in enumerate('DANGER'):
            h0=116+row*79
            region=art[h0:h0+65,x:x+56]
            region+=(rgb('ddd6bf')-region)*mask(ch)
        u=128 if half==0 else 57
        box(u,164,70,402,'181a1a')
        yy,xx=np.mgrid[:402,:70]
        art[164:566,u:u+70][(yy+(-1 if half==0 else 1)*.94*xx+36)%97<46]=rgb('d2ab57')
        # Tiny pale bars are paint accents, without readable secondary text.
        for i in range(3):box(u+6,108+i*14,54-i*4,6,'d6ac95')
        box(u+3,582,63,6,'dfb59e')
    image=bpy.data.images.new(NAME,width=w,height=h,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(pixels.ravel())
    image.update()
    image.filepath_raw='//study/seat-cheek31.png'
    image.file_format='PNG'
    image.pack()
    assert image.packed_file
    material=bpy.data.materials.new(MAT)
    material.use_nodes=True
    tree=material.node_tree
    shader=tree.nodes['Principled BSDF']
    shader.inputs['Metallic'].default_value=.06
    shader.inputs['Roughness'].default_value=.548
    shader.inputs['Specular IOR Level'].default_value=.25
    coords=tree.nodes.new('ShaderNodeUVMap');coords.uv_map=UV;coords.location=(-723,289)
    tex=tree.nodes.new('ShaderNodeTexImage');tex.image=image;tex.location=(-487,289)
    tex.extension='EXTEND'
    tree.links.new(coords.outputs[0],tex.inputs[0])
    tree.links.new(tex.outputs[0],shader.inputs['Base Color'])
    tree.nodes.active=tex
    return image,material
