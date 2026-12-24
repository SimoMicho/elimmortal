import bpy, math, os
OUT = os.environ.get('IMM_PREV', os.path.dirname(os.path.abspath(__file__)))
def preview(name, scale=2.5, cz=1.05, yaws=(0, 50, 180)):
    s = bpy.context.scene; objs = [o for o in s.collection.objects if o.type == 'MESH']; s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True
    for n in s.world.node_tree.nodes:
        if n.type == 'BACKGROUND': n.inputs[0].default_value = (.35, .38, .5, 1)
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); s.collection.objects.link(co); s.camera = co; c.lens = 70
    l = bpy.data.lights.new('l', 'SUN'); l.energy = 3.2; l.angle = .1; lo = bpy.data.objects.new('l', l); s.collection.objects.link(lo)
    s.render.engine = 'CYCLES'; s.cycles.samples = 16; s.cycles.use_denoising = True; s.view_settings.view_transform = 'Standard'
    s.render.resolution_x = 620; s.render.resolution_y = 800
    for i, y in enumerate(yaws):
        a = math.radians(y); d = scale * 2.35; co.location = (math.sin(a) * d, -math.cos(a) * d, cz + .25); co.rotation_euler = (math.radians(87.5), 0, a); lo.rotation_euler = (.75, 0, a + .6)
        s.render.filepath = os.path.join(OUT, '%s_%d.png' % (name, i)); bpy.ops.render.render(write_still=True)
