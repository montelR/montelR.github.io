"""Original Indigo Relay holographic constellation, not a literal infrastructure map.
Run Blender 4.5 LTS: blender -b -t 6 --python scripts/render_relay_constellation.py -- --output PATH [--preview]
"""
import bpy,math,random,sys,argparse
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--preview',action='store_true')
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);args.output.mkdir(parents=True,exist_ok=True)
random.seed(7192)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=900;scene.render.resolution_y=760;scene.render.resolution_percentage=70 if args.preview else 100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
world=scene.world;world.use_nodes=True;world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.0025,.004,.012,1);world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.3
def glow(name,c,strength=1):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');e.inputs['Color'].default_value=(*c,1);e.inputs['Strength'].default_value=strength
    m.node_tree.links.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs['Surface']);return m
def matte(name,c,metal=.5,rough=.35):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
def curve(name,pts,mat,r=.012,cyclic=False):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=r;data.bevel_resolution=2
    sp=data.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,pt in zip(sp.points,pts):p.co=(*pt,1)
    sp.use_cyclic_u=cyclic;o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);o.data.materials.append(mat);return o
def ring(name,pos,r,mat,width=.013,start=0,span=2*pi,tilt=0,n=128):
    x,y,z=pos;pts=[(x+r*cos(t),y+r*sin(t)*cos(tilt),z+r*sin(t)*sin(tilt)) for t in [start+span*i/(n-1) for i in range(n)]]
    return curve(name,pts,mat,width)
def sphere(name,pos,r,mat,segments=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=12,radius=r,location=pos)
    o=bpy.context.object;o.name=name;o.data.materials.append(mat)
    for poly in o.data.polygons:poly.use_smooth=True
    return o
navy=matte('Graphite blue core',(.017,.027,.056),.45,.22)
cyan=glow('Gateway icy cyan',(.23,.78,1),3.5)
ice=glow('Data pulse',(.64,.89,1),7)
purple=glow('Authorized scope',(.62,.32,1),2.6)
aqua=glow('Verified snapshot',(.12,.86,.92),2.6)
green=glow('Targeted evidence',(.38,1,.73),2.6)
route=glow('Route filament',(.16,.48,.94),1.8)
dim=glow('Dim navigation ring',(.13,.29,.59),.7)
dimviolet=glow('Nebula violet',(.3,.14,.65),.82)
white=glow('Holographic annotation',(.78,.91,1),1.2)
# Original spiral point cloud: octahedral specks with varying emissive material
# and scale, not an imported galaxy texture or game asset.
stars=[glow('Distant blue stars',(.07,.17,.48),.65),glow('Icy stars',(.17,.45,.93),1.15),glow('Blue violet stars',(.28,.13,.69),.55),glow('Warm stars',(.97,.69,.34),1.7),glow('Dim dust',(.06,.08,.19),.48)]
verts=[];faces=[];indices=[]
def speck(x,y,z,r,idx):
    k=len(verts);verts.extend([(x+r,y,z),(x-r,y,z),(x,y+r,z),(x,y-r,z),(x,y,z+r),(x,y,z-r)])
    fs=[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]
    faces.extend(tuple(k+j for j in f) for f in fs);indices.extend([idx]*8)
for i in range(4400):
    radius=3.58*(random.random()**.71);arm=i%3;theta=arm*2*pi/3+radius*1.65+random.gauss(0,.26+.08*radius)
    x=radius*cos(theta);y=radius*sin(theta);z=-.49+random.gauss(0,.085+.038*radius)
    size=random.uniform(.006,.015)
    if random.random()<.045:size*=2.0
    idx=random.choices(range(5),[.34,.20,.23,.025,.205])[0];speck(x,y,z,size,idx)
for i in range(90):
    x=random.uniform(-3.55,3.55);y=random.uniform(-2.8,2.8);z=random.uniform(-.34,1.02)
    if (x*x+y*y)<1.1:continue
    speck(x,y,z,random.uniform(.007,.017),random.choice([0,1,2,4]))
mesh=bpy.data.meshes.new('Original spiral field');mesh.from_pydata(verts,[],faces);mesh.update();ob=bpy.data.objects.new('Conceptual starfield',mesh);scene.collection.objects.link(ob)
for m in stars:ob.data.materials.append(m)
for poly,idx in zip(mesh.polygons,indices):poly.material_index=idx
# Thin navigation grid and segmented concentric tracks.
for j,r in enumerate([.75,1.45,2.2,2.95,3.55]):
    for k in range(12):
        ring('Segmented orbit '+str(j), (0,0,-.46),r,dim,.006,start=k*2*pi/12+.035,span=2*pi/12-.07,n=16)
for k in range(12):
    t=k*pi/6;curve('Radial tick',[(3.48*cos(t),3.48*sin(t),-.45),(3.63*cos(t),3.63*sin(t),-.45)],dim,.008)
# Four labeled logical destinations; exact public-safe workflow.
coords={
 '01':Vector((-2.35,.54,.27)), '02':Vector((0,0,.43)),
 '03':Vector((2.21,.83,.60)), '04':Vector((1.63,-1.88,.23))
}
styles={'01':(purple,'01  SCOPE',.18),'02':(cyan,'02  GATEWAY',.29),'03':(aqua,'03  SNAPSHOT',.19),'04':(green,'04  EVIDENCE',.18)}
labels=[]
for key,P in coords.items():
    m,caption,r=styles[key];sphere(key+' core',P,r*.64,m)
    sphere(key+' luminous nucleus',P,r*.27,ice)
    for a in [-pi/4,pi/4]:
        ring(key+' tilted orbital trace',P,r*1.38,m,.017,tilt=a)
    ring(key+' outer locator',P,r*1.7,m,.009,n=96)
    ring(key+' faint locator',P,r*2.05,dim,.008,n=96)
    # Dotted drop line establishes depth from the navigation plane.
    for k in range(7):
        z=-.44+(P.z+.44)*k/7;sphere(key+' depth marker',(P.x,P.y,z),.016,dim,16)
    ring(key+' plane anchor',(P.x,P.y,-.45),r*1.65,m,.008,n=72)
    # The annotations face the viewing camera; offsets are local map positions.
    offset={'01':(-.17,.18,.52),'02':(0,.04,1.20),'03':(.1,.09,.5),'04':(1.04,-.10,.42)}[key]
    loc=P+Vector(offset)
    t=bpy.data.curves.new(key+' map annotation','FONT');t.body=caption;t.align_x='CENTER';t.align_y='CENTER';t.size=.195 if key!='02' else .224;t.extrude=.0003
    o=bpy.data.objects.new(key+' map annotation',t);scene.collection.objects.link(o);o.location=loc;o.data.materials.append(white);labels.append(o)
# Curved logical request path: scope -> gateway -> snapshot -> evidence.
def arc(a,b,lift,side):
    d=b-a;perp=Vector((-d.y,d.x,0)).normalized()
    return [a.lerp(b,t)+perp*(side*sin(pi*t))+Vector((0,0,lift*sin(pi*t))) for t in [i/100 for i in range(101)]]
paths=[];pulses=[]
for a,b,lift,side in [('01','02',.40,-.27),('02','03',.5,.31),('03','04',.37,.30)]:
    pts=arc(coords[a],coords[b],lift,side);paths.append(pts);curve(a+' to '+b+' logical route',pts,route,.021)
    # Faint parallel navigation line accents only; not independent logical links.
    curve('Route highlight',[(p.x,p.y,p.z+.024) for p in pts],dim,.006)
    o=sphere('Illustrative data pulse',pts[25],.062,ice,16);pulses.append(o)
# Extra tilted central orbital traces around the gateway; different plane from galaxy.
for i,tilt in enumerate([.65,-.65,1.2]):
    ring('Gateway central orbit',coords['02'],.62+i*.08,cyan if i==0 else dim,.011,start=.12+i*.55,span=2*pi-.56,tilt=tilt)
def aim(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,pos,power,size,color):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;d.color=color;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;aim(o,(0,0,0))
area('Soft cool fill',(-2,-4,5),220,5,(.55,.77,1));area('Violet fill',(4,2,5),170,3,(.64,.38,1))
cam=bpy.data.objects.new('Orbital map camera',bpy.data.cameras.new('Orbital map camera'));scene.collection.objects.link(cam);cam.data.type='ORTHO';cam.data.ortho_scale=8.0;scene.camera=cam
# Postprocess only the original emissive geometry; soft restrained glow.
scene.use_nodes=True;n=scene.node_tree.nodes;n.clear();r=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH'
try:g.threshold=1.25;g.size=7
except Exception:pass
scene.node_tree.links.new(r.outputs['Image'],g.inputs['Image']);out=n.new('CompositorNodeComposite');scene.node_tree.links.new(g.outputs['Image'],out.inputs['Image'])
count=13
for i in ([6] if args.preview else range(count)):
    t=i/(count-1);theta=math.radians(-15+30*t)
    cam.location=(9.0*sin(theta),-9.0*cos(theta),8.6+.3*sin(pi*t));aim(cam,(0,0,.04))
    for label in labels:label.rotation_euler=cam.rotation_euler
    for j,(o,pts) in enumerate(zip(pulses,paths)):
        phase=(.16+t*.72+j*.18)%1.0;o.location=pts[int(phase*100)]
    scene.render.filepath=str(args.output/f'frame-{i:02}.png');bpy.ops.render.render(write_still=True)
if not args.preview:
    scene.render.filepath='//frame-';bpy.ops.wm.save_as_mainfile(filepath=str(args.output/'indigo-relay-constellation.blend'),compress=True)
