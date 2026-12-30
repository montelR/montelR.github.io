"""Create original phone geometry with the portfolio's approved RGB screenshot.
Run: blender -b -t 6 --python scripts/render_underlay_device.py -- --output PATH [--preview]
"""
import argparse, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
from math import sin,cos,pi
ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--preview',action='store_true')
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
out=args.output;out.mkdir(parents=True,exist_ok=True)
source=Path(__file__).resolve().parents[1]/'public/assets/audio-player.webp'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=True
scene.render.resolution_x=720;scene.render.resolution_y=820;scene.render.resolution_percentage=65 if args.preview else 100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=True
scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
scene.world.color=(.11,.11,.11)
root=bpy.data.objects.new('Device pivot',None);scene.collection.objects.link(root)
def mat(name, color, metallic=0, rough=.3):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metallic;p.inputs['Roughness'].default_value=rough
    return m
rim=mat('Brushed graphite titanium',(.1,.12,.17),.72,.28)
edge=mat('Polished bevel',(.18,.22,.28),.83,.2)
bezel=mat('Obsidian glass',(.008,.012,.02),.24,.2)
button=mat('Machined side controls',(.22,.25,.32),.75,.23)
screen=bpy.data.materials.new('Actual public 1.1 screen');screen.use_nodes=True
n=screen.node_tree.nodes;n.clear();links=screen.node_tree.links
tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(source));tex.image.pack()
em=n.new('ShaderNodeEmission');em.inputs['Strength'].default_value=.92
links.new(tex.outputs['Color'],em.inputs['Color']);links.new(em.outputs[0],n.new('ShaderNodeOutputMaterial').inputs['Surface'])
def contour(w,h,r,n=14):
    pts=[]
    for cx,cz,start in [(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)]:
        for i in range(n+1):
            a=math.radians(start+90*i/n);pts.append((cx+r*cos(a),cz+r*sin(a)))
    return pts
def slab(name,w,h,r,front,back,material,bevel=0,uv=False):
    pts=contour(w,h,r);count=len(pts)
    verts=[(x,front,z) for x,z in pts]+[(x,back,z) for x,z in pts]
    faces=[tuple(range(count)),tuple(range(count,2*count))[::-1]]+[(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
    # side winding outward
    faces[2:]=[tuple(reversed(f)) for f in faces[2:]]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);scene.collection.objects.link(o);o.parent=root;o.data.materials.append(material)
    if uv:
        layer=mesh.uv_layers.new(name='Screen UV')
        for p in mesh.polygons:
            for li in p.loop_indices:
                x,y,z=mesh.vertices[mesh.loops[li].vertex_index].co
                layer.data[li].uv=(x/w+.5,z/h+.5)
    if bevel:
        b=o.modifiers.new('Soft machined edges','BEVEL');b.width=bevel;b.segments=4
        b.affect='EDGES'
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o
slab('Metal enclosure',1.44,3.04,.198,-.077,.09,rim,.029)
slab('Front polished rim',1.425,3.025,.195,-.098,-.055,edge,.012)
slab('Black cover glass edge',1.39,2.99,.18,-.111,-.096,bezel,.008)
slab('Published player artwork',1.306,1.306*1380/637,.128,-.117,-.113,screen,uv=True)
# A fully modeled back is required for genuine vertical-axis rotation.
backmat=mat('Satin graphite rear cover',(.075,.085,.115),.30,.34)
camera_bump=mat('Rear camera island',(.115,.135,.18),.55,.26)
lensglass=mat('Optical black glass',(.012,.024,.042),.25,.11)
slab('Satin rear panel',1.392,2.988,.174,.083,.114,backmat,.009)
island=slab('Illustrative rear camera island',.49,.58,.11,.105,.154,camera_bump,.018)
island.location.x=.365;island.location.z=1.105
def rear_cylinder(name,x,z,y,r,depth,material):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=depth,location=(x,y,z),rotation=(math.pi/2,0,0))
    o=bpy.context.object;o.name=name;o.parent=root;o.data.materials.append(material)
    mod=o.modifiers.new('Lens edge finish','BEVEL');mod.width=.008;mod.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o
for x,z in [(.365,1.245),(.365,.976)]:
    rear_cylinder('Polished camera surround',x,z,.159,.133,.044,edge)
    rear_cylinder('Rear optical disc',x,z,.184,.104,.015,lensglass)
rear_cylinder('Illustrative flash',.515,1.105,.162,.032,.017,mat('Flash glass',(.60,.66,.74),.15,.22))
# A subtle original audio-wave inlay, rather than a copied manufacturer mark.
wave=bpy.data.curves.new('Rear wave inlay','CURVE');wave.dimensions='3D';wave.bevel_depth=.008;wave.bevel_resolution=3
sp=wave.splines.new('POLY');pts=[(-.19,0),(-.12,0),(-.09,.08),(-.04,-.1),(0,.15),(.04,-.1),(.09,.08),(.12,0),(.19,0)]
sp.points.add(len(pts)-1)
for p,(x,z) in zip(sp.points,pts):p.co=(x,.116,z,1)
wo=bpy.data.objects.new('Original audio mark',wave);scene.collection.objects.link(wo);wo.parent=root;wo.data.materials.append(edge)

def side(name,x,z,h):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,.008,z));o=bpy.context.object;o.name=name;o.parent=root
    o.scale=(.045,.07,h);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(button);b=o.modifiers.new('Inset buttons','BEVEL');b.width=.021;b.segments=4;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
side('Volume up',-.722,.61,.22);side('Volume down',-.722,.30,.22);side('Sleep wake',.722,.30,.40)
def aim(obj,pt):obj.rotation_euler=(Vector(pt)-obj.location).to_track_quat('-Z','Y').to_euler()
def area(name,pos,size,power,color):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
    o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;aim(o,(0,0,0))
area('Large softbox',(-3,-4,5),5,400,(.82,.91,1))
area('Cyan edge',(-3,1.5,1),3,340,(.29,.76,1))
area('Magenta rim',(3,1,1.5),3,420,(.78,.37,1))
area('White reflection strip',(4,-3,1),2,250,(1,.97,.91))
area('Rear softbox',(0,4,4),4,260,(.86,.91,1))
cam=bpy.data.objects.new('Product camera',bpy.data.cameras.new('Product camera'));scene.collection.objects.link(cam)
cam.location=(0,-10,.15);aim(cam,(0,0,0));cam.data.type='ORTHO';cam.data.ortho_scale=3.8;scene.camera=cam
angles=list(range(0,360,10))
indices=[0,9,18,27] if args.preview else range(len(angles))
for i in indices:
    angle=angles[i];root.rotation_euler=(math.radians(1.8),math.radians(-3.5),math.radians(angle));root.location.z=0.005
    scene.render.filepath=str(out/f'frame-{i:02d}.png')
    bpy.ops.render.render(write_still=True)
if not args.preview:
    root.rotation_euler=(math.radians(1.8),0,math.radians(0))
    tex.image.filepath='//../public/assets/audio-player.webp'
    scene.render.filepath='//frame-'
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'audio-underlay-device.blend'),compress=True)
