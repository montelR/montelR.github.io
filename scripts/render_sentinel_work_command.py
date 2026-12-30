"""Original conceptual Sentinel Work application command center, illustrative only."""
import bpy, math, sys, argparse, json
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
from mathutils import Vector, Matrix
from math import sin,cos,pi
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--preview',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.output.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=20 if not a.preview else 12;scene.cycles.use_denoising=True
scene.render.resolution_x=960;scene.render.resolution_y=608;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.view_settings.view_transform='AgX';scene.render.film_transparent=False
world=scene.world;world.use_nodes=True;world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.012,.018,.03,1);world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.4
def material(name,color,metal=.4,rough=.3):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;return m
def glow(name,c,s=2):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');e.inputs['Color'].default_value=(*c,1);e.inputs['Strength'].default_value=s;m.node_tree.links.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs['Surface']);return m
graphite=material('Satin graphite',(.032,.045,.064),.7,.32)
dark=material('Ceramic black',(.012,.021,.034),.38,.38)
titan=material('Beveled titanium',(.12,.16,.20),.76,.27)
glass=material('Deep smoked display',(.009,.020,.035),.15,.46)
ground=material('Midnight studio',(.011,.016,.026),.18,.48)
white=glow('Ice typography',(.69,.88,1),1.7)
dimwhite=glow('Faint instrument markings',(.49,.67,.80),1.1)
cyan=glow('Discovery cyan',(.16,.72,.95),2.9)
blue=glow('Preparation periwinkle',(.38,.49,1),2.6)
amber=glow('Human review amber',(1,.48,.075),3.1)
mint=glow('Verified receipt green',(.14,.88,.56),2.5)
rail=glow('Route track',(.20,.42,.56),.82)
dossierGlow=glow('Application payload outline',(.92,.65,.25),4.0)
colors=[cyan,blue,amber,mint]
def assign(o,mat):
 o.data.materials.append(mat);return o
def cube(name,loc,size,mat,bevel=.055,quat=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if quat:o.rotation_mode='QUATERNION';o.rotation_quaternion=quat
 if bevel:
  b=o.modifiers.new('Soft machined edges','BEVEL');b.width=bevel;b.segments=3
  n=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return assign(o,mat)
def line(name,pts,mat,r=.012,closed=False):
 d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=3
 s=d.splines.new('POLY');s.points.add(len(pts)-1)
 for a,v in zip(s.points,pts):a.co=(*v,1)
 s.use_cyclic_u=closed;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);return assign(o,mat)
def rect(name,x,y,z,w,h,mat,r=.012):
 return line(name,[(x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z)],mat,r,True)
def sphere(name,loc,r,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r,location=loc);o=bpy.context.object;o.name=name;assign(o,mat)
 for f in o.data.polygons:f.use_smooth=True
 return o
def aim(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,power,size,color,pt=(0,0,.5)):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;aim(o,pt)
light('Broad studio key',(1,-5,8),850,6,(.72,.85,1))
light('Cool side rim',(-6,2,4),900,5,(.29,.57,1))
light('Warm gate rim',(6,2,5),700,4,(1,.60,.25))
light('Front fill',(-1,-6,3),350,4,(.60,.78,1))
# Physical control deck: machined bevels, seam and independent channel.
cube('Studio ground',(0,0,-.45),(200,200,.2),ground,.0)
cube('Console aluminum foot',(0,0,-.10),(9.12,3.82,.18),titan,.09)
cube('Graphite monolithic command deck',(0,0,.09),(9.35,4.0,.32),graphite,.13)
cube('Inset black glass workspace',(0,0,.27),(9.05,3.70,.10),dark,.07)
rect('Outer recessed trim',0,0,.332,9.00,3.58,rail,.008)
# Front dashboard markings and vent apertures.
for x in (-3.83,3.83):
 for j in range(7):
  cube('Recessed ventilation fin',(x-.28+j*.095,-1.65,.34),(.040,.22,.015),titan,.007)
# transport track -- no independent routes or real telemetry
for y in [-.84,-.42]:
 cube('Physical data transport rail',(0,y,.37),(8.65,.095,.045),titan,.014)
 line('Rail emissive edge',[(-4.21,y,.397),(4.21,y,.397)],rail,.008)
for k in range(68):
 x=-4.12+k*.124
 cube('Vector rail graduation',(x,-.63,.343),(.052,.09,.015),rail,.003)
# Panel plane local right/up/normal; slightly inclined toward the overhead camera.
U=Vector((1,0,0));V=Vector((0,.42,.9075)).normalized();N=U.cross(V).normalized()
Q=Matrix((U,V,N)).transposed().to_quaternion()
def local(center,x,y,z=0):return Vector(center)+U*x+V*y+N*z
def panel_line(name,center,pts,mat,r=.018,closed=False):
 return line(name,[local(center,x,y,z=.142) for x,y in pts],mat,r,closed)
def panel_rect(name,c,w,h,mat,r=.008):
 return panel_line(name,c,[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],mat,r,True)
def txt(name,body,center,x,y,size,mat,align='CENTER',depth=.12):
 d=bpy.data.curves.new(name,'FONT');d.body=body;d.align_x=align;d.align_y='CENTER';d.size=size;d.extrude=.00025
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=local(center,x,y,depth);o.rotation_mode='QUATERNION';o.rotation_quaternion=Q;return assign(o,mat)
def circle(name,c,x,y,r,mat,width=.017,segments=64):
 return panel_line(name,c,[(x+r*cos(2*pi*i/segments),y+r*sin(2*pi*i/segments)) for i in range(segments)],mat,width,True)
names=['DISCOVER','PREPARE','REVIEW','VERIFY'];sub=['SOURCE MATCH','APPLICATION DRAFT','HUMAN APPROVAL','SUBMISSION RECEIPT']
xs=[-3.21,-1.07,1.07,3.21]
for i,x in enumerate(xs):
 m=colors[i];center=Vector((x,.71,1.22))
 # Separate physically distinguishable stations.
 cube(names[i]+' base',(x,.50,.41),(1.88,1.70,.23),graphite,.095)
 cube(names[i]+' inset',(x,.50,.54),(1.67,1.49,.055),dark,.055)
 rect(names[i]+' base locator',x,.5,.576,1.59,1.35,m,.011)
 for side in [-1,1]:
  cube('Panel mounting bracket',(x+side*.62,.91,.74),(.16,.32,.47),titan,.045)
 cube(names[i]+' instrument housing',center,(1.86,1.33,.20),graphite,.075,Q)
 cube(names[i]+' display glass',local(center,0,0,.07),(1.72,1.19,.09),glass,.045,Q)
 # top/bottom bars and subtle horizontal etched ticks
 panel_rect(names[i]+' illuminated trim',center,1.65,1.10,m,.007)
 panel_line('Display header rule',center,[(-.72,.31),(.72,.31)],dimwhite,.005)
 txt('Stage number',f'{i+1:02d}',center,-.68,.45,.112,m,'LEFT')
 txt('Stage name',names[i],center,.14,.45,.152,white)
 txt('Stage subtitle',sub[i],center,0,-.43,.103,dimwhite)
 # each instrument has its own original schematic pictogram
 if i==0:
  circle('Discovery lens',center,-.10,.04,.205,m,.022)
  panel_line('Lens handle',center,[(.06,-.12),(.28,-.31)],m,.037)
  for j in range(3):panel_line('Discovery source lines',center,[(.30,.22-j*.10),(.64,.22-j*.10)],dimwhite,.008)
 elif i==1:
  panel_line('Application file',center,[(-.26,-.28),(-.26,.24),(.12,.24),(.28,.08),(.28,-.28)],m,.022,True)
  panel_line('Document fold',center,[(.12,.24),(.12,.08),(.28,.08)],m,.015)
  for j,w in enumerate([.30,.34,.24]):panel_line('Draft content line',center,[(-.15,.035-j*.1),(-.15+w,.035-j*.1)],m,.009)
 elif i==2:
  panel_line('Human review shield',center,[(0,.28),(.30,.16),(.27,-.05),(.17,-.20),(0,-.30),(-.17,-.20),(-.27,-.05),(-.30,.16)],m,.021,True)
  panel_line('Review pause left',center,[(-.073,.12),(-.073,-.12)],m,.028)
  panel_line('Review pause right',center,[(.073,.12),(.073,-.12)],m,.028)
 elif i==3:
  circle('Receipt verification ring',center,0,-.01,.27,m,.020)
  panel_line('Verified evidence tick',center,[(-.14,-.03),(-.035,-.14),(.16,.13)],m,.033)
 # station indicator and pickup point on the transport rail
 for j in range(3):
  sphere('Station status dot',(x+(-.13+j*.13),-.11,.568),.026,m if j==0 else rail)
 rect(names[i]+' transport checkpoint',x,-.63,.415,1.40,.60,m,.009)
 for dx in [-.70,.70]:
  cube('Gate rail stop',(x+dx,-.63,.44),(.065,.68,.08),titan,.016)
# Synthetic application payload waiting at human review. Raised document tablet
# is separate from the fixed stations and can later be translated along rail.
payload=Vector((.37,-.94,1.05))
cube('Dossier floating graphite tablet',payload,(1.18,.83,.095),graphite,.05,Q)
cube('Dossier luminous interface',local(payload,0,0,.038),(1.10,.76,.042),glass,.03,Q)
panel_rect('Dossier edge',payload,1.05,.73,dossierGlow,.013)
txt('Dossier heading','APPLICATION',payload,0,.255,.112,white)
panel_line('Dossier horizontal divider',payload,[(-.43,.14),(.43,.14)],dossierGlow,.007)
for y,w in [(0.05,.78),(-.04,.68),(-.13,.47)]:
 panel_line('Synthetic dossier line',payload,[(-.40,y),(-.40+w,y)],white,.008)
txt('Dossier gate state','PENDING REVIEW',payload,0,-.264,.083,amber)
# Projected docking halo behind the payload on the rail.
for i in range(2):
 r=.60+i*.08
 line('Dossier docking ellipse',[(payload.x+r*cos(t),-.62+(.32+i*.04)*sin(t),.432) for t in [2*pi*j/64 for j in range(64)]],dossierGlow,.009,True)
# Small directional arrows between each station, integrated into the transport.
for x in [-2.14,0,2.14]:
 for j in [-.15,.12]:
  line('Route arrow',[(x+j-.085,-.76,.43),(x+j+.055,-.63,.43),(x+j-.085,-.50,.43)],rail,.016)
# Front identity plate on a slight ramp, with tiny engraved-like details.
front=Vector((0,-1.47,.45))
frontU=Vector((1,0,0));frontV=Vector((0,.82,.572)).normalized();frontN=frontU.cross(frontV).normalized()
frontQ=Matrix((frontU,frontV,frontN)).transposed().to_quaternion()
cube('Identity plate',front,(3.8,.56,.075),graphite,.044,frontQ)
def front_text(body,x,y,size,mat):
 d=bpy.data.curves.new(body,'FONT');d.body=body;d.align_x='CENTER';d.align_y='CENTER';d.size=size
 o=bpy.data.objects.new(body,d);scene.collection.objects.link(o);o.location=front+frontU*x+frontV*y+frontN*.045;o.rotation_mode='QUATERNION';o.rotation_quaternion=frontQ;assign(o,mat)
front_text('SENTINEL WORK',0,.10,.21,white)
front_text('CONTROLLED APPLICATION PIPELINE',0,-.12,.112,white)
# Subtle LEDs distributed on front console; not actual telemetry.
for i,x in enumerate(xs):
 for j in range(2):
  cube('Deck instrument marker',(x+.13*j,-1.34,.36),(.09,.09,.03),colors[i],.012)
# Orthographic studio composition.
cam=bpy.data.objects.new('Studio camera',bpy.data.cameras.new('Studio camera'));scene.collection.objects.link(cam);cam.data.type='ORTHO';cam.data.ortho_scale=10.4;cam.location=(1.6,-12.4,8.5);aim(cam,(0,0,.65));scene.camera=cam
# Soft glow, not excessive bloom.
scene.use_nodes=True;nodes=scene.node_tree.nodes;nodes.clear()
rr=nodes.new('CompositorNodeRLayers');g=nodes.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH'
try:g.inputs['Threshold'].default_value=1.3
except Exception:pass
nodes=scene.node_tree.nodes;out=nodes.new('CompositorNodeComposite');scene.node_tree.links.new(rr.outputs['Image'],g.inputs['Image']);scene.node_tree.links.new(g.outputs['Image'],out.inputs['Image'])
# Project exact panel bounds from the actual camera for accessible webpage hotspots.
bpy.context.view_layer.update()
bounds=[]
for x in xs:
 c=Vector((x,.71,1.22))
 points=[world_to_camera_view(scene,cam,local(c,dx,dy,.12)) for dx in (-.93,.93) for dy in (-.665,.665)]
 left,right=min(p.x for p in points),max(p.x for p in points)
 top,bottom=1-max(p.y for p in points),1-min(p.y for p in points)
 bounds.append([round(100*(left+right)/2,5),round(100*(top+bottom)/2,5),round(100*(right-left),5),round(100*(bottom-top),5)])
(a.output/'checkpoint-bounds.json').write_text(json.dumps(bounds,indent=2)+'\n',encoding='utf-8')
# Move a single grouped conceptual dossier along the physical track. The four
# checkpoints show the staged illustration, not an actual candidate or submission.
prefixes=('Dossier floating','Dossier luminous','Dossier edge','Dossier heading','Dossier horizontal','Synthetic dossier line','Dossier gate state','Dossier docking ellipse')
moving=[o for o in scene.objects if o.name.startswith(prefixes)]
assert len(moving)>=8,len(moving)
original={o.name:o.location.copy() for o in moving}
status=bpy.data.objects['Dossier gate state']
status_text=['SOURCE MATCH','DRAFT READY','PENDING REVIEW','RECEIPT CHECK']
payload_colors=[(.29,.75,1),(.55,.62,1),(1,.58,.17),(.28,.93,.67)]
emission=next(n for n in dossierGlow.node_tree.nodes if n.type=='EMISSION')
def position_payload(i):
 progress=i/18
 offset=xs[0]+(xs[-1]-xs[0])*progress-payload.x
 stage=min(3,int(progress*3+.5))
 for o in moving:o.location=original[o.name]+Vector((offset,0,0))
 status.data.body=status_text[stage]
 status.data.materials.clear();status.data.materials.append(colors[stage])
 emission.inputs['Color'].default_value=(*payload_colors[stage],1)
 bpy.context.view_layer.update()
# Store a poster at the human gate; script regenerates all sequence frames.
for i in ([12] if a.preview else range(19)):
 position_payload(i)
 scene.render.filepath=str(a.output/f'frame-{i:02}.png')
 bpy.ops.render.render(write_still=True)
position_payload(12)
scene.render.filepath='//frame-12.png'
bpy.ops.wm.save_as_mainfile(filepath=str(a.output/'sentinel-work-command-center.blend'),compress=True)

