import bpy,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import headshape as hs, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
for i,(n,p) in enumerate([('corky',hs.CORKY),('mokina',hs.MOKINA)]):
    for j,yaw in enumerate((0,-45,45)):
        P,U,V=hs.grid(129,97,p); h,w=U.shape
        vs=[(x,-y,z) for x,y,z in P.reshape(-1,3)]
        fs=[(r*w+c,r*w+c+1,(r+1)*w+c+1,(r+1)*w+c) for r in range(h-1) for c in range(w-1)]
        m=bpy.data.meshes.new(n); m.from_pydata(vs,[],fs)
        uv=m.uv_layers.new(); 
        for l in m.loops: uv.data[l.index].uv=(U.reshape(-1)[l.vertex_index],V.reshape(-1)[l.vertex_index])
        for q in m.polygons:q.use_smooth=True
        o=bpy.data.objects.new(n,m); bpy.context.collection.objects.link(o); o.location=(j*2.8,0,-i*3.4); o.rotation_euler[2]=math.radians(yaw)
        mt=bpy.data.materials.new(n); mt.use_nodes=True; nt=mt.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex','head_%s.png'%n))
        b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8; m.materials.append(mt)
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(co); c.type='ORTHO'; c.ortho_scale=9; co.location=(2.8,-12,-1.6); co.rotation_euler=(math.pi/2,0,0)
s=bpy.context.scene; s.camera=co
l=bpy.data.lights.new('l','SUN'); l.energy=3; lo=bpy.data.objects.new('l',l); lo.rotation_euler=(.8,.3,.3); bpy.context.collection.objects.link(lo)
s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True
for n in s.world.node_tree.nodes:
    if n.type=='BACKGROUND': n.inputs[0].default_value=(.5,.5,.5,1)
s.render.engine='CYCLES'; s.cycles.samples=12; s.view_settings.view_transform='Standard'
s.render.resolution_x=1200; s.render.resolution_y=950; s.render.filepath=sys.argv[-1]; bpy.ops.render.render(write_still=True)
