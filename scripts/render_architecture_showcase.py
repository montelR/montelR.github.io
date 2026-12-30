"""Render sanitized, conceptual four-layer architecture exploders in Blender.
Run: blender -b -t 6 --python scripts/render_architecture_showcase.py -- --output PATH [--preview]
"""
import bpy, math, argparse, sys
from pathlib import Path
from mathutils import Vector
from math import pi,cos,sin
ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--preview',action='store_true')
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);args.output.mkdir(parents=True,exist_ok=True)
CONFIG={
 'indigo-relay': {
  'names':['Authorized scope','Bounded request','Verified snapshot','Targeted evidence'],
  'icons':['document','gate','stack','evidence'],
  'colors':[(.50,.31,.93),(.35,.57,.98),(.13,.75,.89),(.37,.89,.69)]},
 'sentinel-work': {
  'names':['Browser state','Verified inputs','Human review','Evidence and outcome'],
  'icons':['browser','document','review','evidence'],
  'colors':[(.32,.53,.90),(.18,.75,.81),(.97,.64,.27),(.42,.86,.58)]}
}
def aim(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def material(name,color,metal=.0,rough=.3,emit=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    if emit:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emit
    return m
def capsule(name,loc,dim,mat,parent=None,bevel=.08):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    if bevel:
        b=o.modifiers.new('Rounded edges','BEVEL');b.width=bevel;b.segments=4
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    if parent:o.parent=parent
    return o
def line(name,points,mat,parent=None,thick=.026):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=thick;c.bevel_resolution=3
    s=c.splines.new('POLY');s.points.add(len(points)-1)
    for p,pt in zip(s.points,points):p.co=(*pt,1)
    o=bpy.data.objects.new(name,c);bpy.context.scene.collection.objects.link(o);o.data.materials.append(mat)
    if parent:o.parent=parent
    return o
def dot(name,loc,r,mat,parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r,location=loc);o=bpy.context.object;o.name=name;o.data.materials.append(mat)
    if parent:o.parent=parent
    return o
def shape(name,pts,z,m,p,thick=.026):
    return line(name,[(x,y,z) for x,y in pts],m,p,thick)
def rect(name,x,y,w,h,z,m,p):
    return shape(name,[(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2),(x-w/2,y-h/2)],z,m,p)
def text(name,body,loc,mat,parent,size=.20,rot=(pi/2,0,0)):
    curve=bpy.data.curves.new(name,'FONT');curve.body=body;curve.size=size;curve.extrude=.0007;curve.align_x='CENTER';curve.align_y='CENTER'
    ob=bpy.data.objects.new(name,curve);bpy.context.scene.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=rot;ob.data.materials.append(mat);ob.parent=parent
def icon(kind,m,p):
    z=.16
    if kind=='document':
        shape('Folded document',[(-.59,-.42),(.60,-.42),(.60,.19),(.33,.45),(-.59,.45),(-.59,-.42)],z,m,p)
        shape('Fold',[(.33,.45),(.33,.19),(.60,.19)],z,m,p)
        for y in [-.18,.02,.21]:shape('Text rule',[(-.38,y),(.18,y)],z,m,p,.018)
        shape('Check mark',[(.13,-.19),(.26,-.31),(.47,-.06)],z,m,p,.035)
    elif kind=='gate':
        shape('Boundary shield',[(0,.48),(.54,.30),(.54,-.05),(.32,-.28),(0,-.48),(-.32,-.28),(-.54,-.05),(-.54,.30),(0,.48)],z,m,p,.03)
        shape('Gate check',[(-.24,-.01),(-.06,-.20),(.27,.18)],z,m,p,.045)
        for x in [-.82,.82]:
            shape('Bounded branch',[(x,-.30),(x,-.12),(x*.74,-.12)],z,m,p,.022)
    elif kind=='stack':
        for i in range(3):
            capsule('Revision source '+str(i),(i*.12-.12,i*.10-.08,.15+i*.052),(1.18,.75,.085),m,p,.045)
            if i==2:
                for y in [-.12,.08,.28]:shape('Stored range',[(-.24,y),(.43,y)],.313,ink,p,.018)
    elif kind=='evidence':
        rect('Evidence card',0,0,1.25,.80,z,m,p)
        for yy in [-.22,0,.22]:shape('Verified line',[(-.42,yy),(.03,yy)],z,m,p,.019)
        shape('Receipt check',[(.13,-.01),(.25,-.18),(.48,.16)],z,m,p,.04)
    elif kind=='browser':
        rect('Browser frame',0,0,1.42,.84,z,m,p);shape('Toolbar',[(-.71,.20),(.71,.20)],z,m,p,.024)
        for x in [-.54,-.39,-.24]:dot('Toolbar control',(x,.31,z),.034,m,p)
        rect('Browser content',-.30,-.12,.46,.43,z,m,p)
        for y in [-.23,-.09,.05]:shape('Verified fields',[(.04,y),(.52,y)],z,m,p,.018)
    elif kind=='review':
        circle=[(.02+.18*cos(i*2*pi/40),.26+.18*sin(i*2*pi/40)) for i in range(41)]
        shape('Reviewer head',circle,z,m,p)
        shape('Reviewer shoulders',[(-.43,-.38),(-.36,-.09),(-.20,.02),(.22,.02),(.39,-.09),(.43,-.38),(-.43,-.38)],z,m,p)
        shape('Approval check',[(.29,-.20),(.43,-.34),(.67,-.01)],z,m,p,.04)
def render_project(name,cfg):
    global ink
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for mesh in bpy.data.meshes:
        if not mesh.users:bpy.data.meshes.remove(mesh)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
    scene.render.resolution_x=760;scene.render.resolution_y=830;scene.render.resolution_percentage=65 if args.preview else 100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.world.color=(.13,.13,.13)
    body=material('Graphite chassis',(.055,.077,.12),.58,.3);ink=material('Dark inset',(.035,.05,.08),.28,.35)
    white=material('Ivory text',(.90,.94,.99),.1,.4,.15);rail=material('Vertical alignment guides',(.42,.56,.78),.28,.3,.25)
    parents=[]
    for i,(label,kind,col) in enumerate(zip(cfg['names'],cfg['icons'],cfg['colors'])):
        p=bpy.data.objects.new(f'{i+1} {label}',None);scene.collection.objects.link(p);parents.append(p)
        a=material(label+' accent',col,.3,.27,.35)
        darker=tuple(x*.18 for x in col);top=material(label+' inset',darker,.32,.26)
        capsule('Precision edge band',(0,0,0),(2.75,1.76,.19),body,p,.10)
        capsule('Colored visual index',(0,0,.084),(2.72,1.73,.082),a,p,.038)
        capsule('Recessed face',(0,0,.131),(2.57,1.57,.058),top,p,.029)
        for x in [-1.08,1.08]:
            for y in [-.61,.61]:dot('Alignment contact',(x,y,.171),.041,a,p)
        icon(kind,a,p)
        text('Layer index',f'{i+1:02}',(-.92,-.895,-.01),white,p,.19)
        # Front edge contains a restrained colored status strip, not telemetry.
        capsule('Accent index strip',(.43,-.883,-.007),(.81,.032,.037),a,p,.016)
    guides=[]
    for idx in range(3):
        for x,y in [(-1.06,-.55),(1.06,.55)]:
            o=capsule('Conceptual connection guide',(0,0,0),(.025,.025,1),rail,bevel=.012);guides.append((idx,x,y,o))
    def area(name,pos,size,power,color):
        d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
        o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;aim(o,(0,0,0))
    area('Large overhead softbox',(-4,-5,7),5,520,(.88,.94,1))
    area('Cyan strip',(-5,2,3),4,400,(.32,.78,1))
    area('Violet strip',(4,3,4),3,440,(.74,.43,1))
    area('Front white fill',(1,-6,2),4,300,(1,.96,.87))
    cam=bpy.data.objects.new('Isometric camera',bpy.data.cameras.new('Isometric camera'));scene.collection.objects.link(cam)
    cam.location=(6.2,-10,5.4);aim(cam,(0,0,0));cam.data.type='ORTHO';cam.data.ortho_scale=6.05;scene.camera=cam
    output=args.output/name;output.mkdir(exist_ok=True)
    indices=[8] if args.preview else range(9)
    for j in indices:
        t=j/8;gap=.47+.71*t
        for i,p in enumerate(parents):
            p.location=(0,0,(1.5-i)*gap)
        for idx,x,y,o in guides:
            z1=parents[idx].location.z;z2=parents[idx+1].location.z
            o.location=(x,y,(z1+z2)/2);o.scale.z=max(.025,z1-z2-.22)
        scene.render.filepath=str(output/f'frame-{j:02d}.png');bpy.ops.render.render(write_still=True)
    if not args.preview:
        scene.render.filepath='//frame-';bpy.ops.wm.save_as_mainfile(filepath=str(output/f'{name}-architecture.blend'),compress=True)
for name,cfg in CONFIG.items():render_project(name,cfg)
