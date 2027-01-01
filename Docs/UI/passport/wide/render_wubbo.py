"""Renders Wubbo on nothing for the preview, in two poses. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P render_wubbo.py
prepare.py draws his eyes."""
import bpy, math, os, sys
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__));R=os.path.join(HERE,'..','..','..','..','Assets','Art','Mascot','')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=R+'Models/Mascot.fbx')
sc=bpy.context.scene
m=bpy.data.materials.new('m');m.use_nodes=True;t=m.node_tree
b=t.nodes['Principled BSDF']
i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(R+'Textures/Mascot_BaseColor.png')
t.links.new(i.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.45
n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(R+'Textures/Mascot_Normal.png');n.image.colorspace_settings.name='Non-Color'
nm=t.nodes.new('ShaderNodeNormalMap');t.links.new(n.outputs[0],nm.inputs['Color']);t.links.new(nm.outputs[0],b.inputs['Normal'])
arm=None;pts=[]
for o in sc.objects:
    print(o.type,o.name,[round(v,3) for v in o.dimensions],o.parent and o.parent.name)
    if o.type=='ARMATURE': arm=o
    if o.type=='MESH':
        o.data.materials.clear();o.data.materials.append(m)
        pts+=[o.matrix_world@Vector(c) for c in o.bound_box]
if arm: print([x.name for x in arm.data.bones])
lo=Vector([min(p[k] for p in pts) for k in range(3)]);hi=Vector([max(p[k] for p in pts) for k in range(3)]);c=(lo+hi)/2;size=max(hi-lo);print(lo,hi)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam
a=math.radians(float(sys.argv[-1]) if sys.argv[-1].lstrip('-').isdigit() else 25)
cam.location=c+Vector((math.sin(a),-math.cos(a),.05))*size*4;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=110
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.8,.84,.9,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.7
l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=2.2;l.rotation_euler=(.9,-.5,0);sc.collection.objects.link(l)
sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=True;sc.render.film_transparent=True
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
for d in p.devices:d.use=d.type=='METAL'
sc.cycles.device='GPU';sc.view_settings.view_transform='Standard'
sc.render.resolution_x=sc.render.resolution_y=700;
from mathutils import Matrix
def shot(name,yaw,rots):
    a=math.radians(yaw)
    cam.location=c+Vector((math.sin(a),-math.cos(a),.05))*size*4;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.objects.active=arm
    for b in arm.pose.bones: b.matrix_basis=Matrix()
    for bn,ax,deg in rots:
        pb=arm.pose.bones[bn];bpy.context.view_layer.update()
        M=arm.matrix_world@pb.matrix;h=M.to_translation()
        N=Matrix.Translation(h)@Matrix.Rotation(math.radians(deg),4,ax)@Matrix.Translation(-h)@M
        pb.matrix=arm.matrix_world.inverted()@N
    bpy.context.view_layer.update()
    sc.render.filepath=os.path.join(HERE,'images',name);bpy.ops.render.render(write_still=True)
shot('wubbo.png',-28,[])
shot('wubbo-points.png',-28,[('Arm_L','Y',-80)])
