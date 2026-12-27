import bpy,math,addon_utils
from mathutils import Vector as V
from char3d import lin,mat,Geo
def setup(samples=12,w=1280,h=720,transparent=False):
    addon_utils.enable('cycles'); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.samples=samples; c.use_denoising=True; c.max_bounces=2; c.diffuse_bounces=1; c.denoising_input_passes='RGB_ALBEDO'; c.denoising_prefilter='NONE'; c.glossy_bounces=1; c.transparent_max_bounces=6; c.use_adaptive_sampling=False; c.caustics_reflective=c.caustics_refractive=False
    c.denoising_use_gpu=False; c.denoising_quality='FAST'
    s.render.use_persistent_data=True; s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=transparent; s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    return s
def world(top,hor,strength):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree; bg=n.nodes['Background']
    tc=n.nodes.new('ShaderNodeTexCoord'); sp=n.nodes.new('ShaderNodeSeparateXYZ'); r=n.nodes.new('ShaderNodeValToRGB'); n.links.new(tc.outputs['Generated'],sp.inputs[0]); n.links.new(sp.outputs['Z'],r.inputs[0]); n.links.new(r.outputs[0],bg.inputs[0])
    r.color_ramp.elements[0].color=lin(hor); r.color_ramp.elements[1].color=lin(top); r.color_ramp.elements[1].position=.55; bg.inputs[1].default_value=strength
def light(kind,loc,to,e,size=3,color=(1,1,1)):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=color
    if kind=='SUN': l.angle=size
    else: l.size=size
    o=bpy.data.objects.new('l',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); return o
def studio(bg='#E3B25C'):
    world('#EAF0FF','#E6DCCB',.38); light('AREA',(-4,-5,6),(0,0,1),380,2,(1,.95,.88)); light('AREA',(5,-3,3),(0,0,1),130,4,(.85,.92,1)); light('AREA',(1,5,5),(0,0,1.2),260,2)
    if bg:
        g=Geo(); vs=[];n=24
        for i in range(n+1):
            t=i/n; 
            if t<.4: y,z=-12+t/.4*15,0
            elif t<.7: a=(t-.4)/.3*math.pi/2; y,z=3+3*math.sin(a),3-3*math.cos(a)
            else: y,z=6,3+(t-.7)/.3*12
            vs+=[(-30,y,z),(30,y,z)]
        g.add(vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],mat('cyc'+bg,bg,.9)); g.obj('cyc')
def cam(loc,to,lens,roll=0):
    s=bpy.context.scene
    if not s.camera:
        c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o; c.clip_end=600
    o=s.camera; o.location=loc; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(V(to)-V(loc)).to_track_quat('-Z','Y'); o.data.lens=lens; return o
def render(path,loc,to,lens,w=1280,h=720,samples=12,transparent=False):
    s=setup(samples,w,h,transparent); cam(loc,to,lens); s.render.filepath=path; s.render.image_settings.color_mode='RGBA' if transparent else 'RGB'; bpy.ops.render.render(write_still=True)
