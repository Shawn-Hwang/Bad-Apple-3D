"""Native Blender VSE edit from local authored scenes without a soundtrack."""
import sys,time
from pathlib import Path
import bpy, json, os
ROOT=Path(__file__).resolve().parents[1]
TAGS=('COLOR_04','COLOR_01','COLOR_06','COLOR_03','COLOR_05')
def flat(shading):
    shading.light = 'FLAT'
    shading.color_type = 'MATERIAL'
    shading.background_type = 'WORLD'
    shading.show_object_outline = False
    shading.show_specular_highlight = False
    shading.show_shadows = False
    shading.show_cavity = False


def link_parameter(control, field, socket, index=-1, expression='p'):
    """A Blender simple-expression driver, so the shot controls stay editable."""
    curve = socket.driver_add('default_value', index)
    driver = curve.driver
    var = driver.variables.new()
    var.name = 'p'
    var.type = 'SINGLE_PROP'
    var.targets[0].id = control
    var.targets[0].data_path = f'["{field}"]'
    driver.expression = expression


def composite(scene):
    # Rebuild the basic photographic effects in Blender for native F12 renders.
    control = next(o for o in scene.objects if o.type == 'EMPTY' and 'split' in o.keys() and 'glow' in o.keys())
    curves = control.animation_data.action.fcurves if control.animation_data and control.animation_data.action else []
    active = {c.data_path for c in curves}
    if not any(f'["{p}"]' in active for p in ('split','glow','blur')):
        return

    scene.use_nodes = True
    scene.render.use_compositing = True
    nt = scene.node_tree
    nt.nodes.clear()
    def make(kind, label, x, y=0):
        o = nt.nodes.new('CompositorNode'+kind)
        o.label = label
        o.location = (x, y)
        o.select = False
        return o
    connect = nt.links.new
    layers = make('RLayers', 'Camera', 0)
    layers.scene = scene
    image = layers.outputs[0]
    if '["diagonal"]' in active:
        # The stock compositor supports the same sloped inversion boundary.
        wipe=make('BoxMask','Oblique wipe',200,-350)
        wipe.inputs['Size'].default_value=(3,3)
        wipe.inputs['Rotation'].default_value=-.491
        link_parameter(control,'diagonal',wipe.inputs['Position'],1,'2.911 - p')
        soften=make('Blur','Wipe edge',410,-350)
        soften.filter_type='FAST_GAUSS'
        soften.inputs['Size'].default_value=(11,11)
        connect(wipe.outputs[0],soften.inputs[0])
        flip=make('Invert','Diagonal inversion',610)
        connect(soften.outputs[0],flip.inputs[0])
        connect(image,flip.inputs[1])
        image=flip.outputs[0]
    if '["split"]' in active:
        box = make('BoxMask','Right of split', 220, -280)
        box.inputs['Size'].default_value = (1, 1)
        link_parameter(control, 'split', box.inputs['Position'], 0, 'p + 0.5')
        inv = make('Invert','Invert', 460)
        connect(box.outputs[0],inv.inputs[0])
        connect(image,inv.inputs[1])
        image = inv.outputs[0]
    if '["glow"]' in active:
        glow = make('Blur','Halo', 685, -274)
        glow.filter_type = 'FAST_GAUSS'
        glow.inputs['Size'].default_value = (6,6)
        connect(image, glow.inputs[0])
        mix = make('MixRGB','Halo strength', 920)
        mix.blend_type = 'SCREEN'
        link_parameter(control, 'glow', mix.inputs[0])
        connect(image, mix.inputs[1])
        connect(glow.outputs[0], mix.inputs[2])
        image = mix.outputs[0]
    if '["blur"]' in active:
        soft = make('Blur','Defocus', 1155)
        soft.filter_type = 'FAST_GAUSS'
        connect(image, soft.inputs[0])
        for i in range(2):
            link_parameter(control, 'blur', soft.inputs['Size'], i, 'min(p, .34) + max(0, p-1)*.13 if p<9 else p')
        image = soft.outputs[0]
    connect(image, make('Composite','Print', 1375).inputs[0])


def native_rate(actions):
    # Affine change of time for all channels, including WORLD, camera,
    # constrained props and Key datablocks. Preserve asymmetric handles.
    import numpy as np
    points=0
    for action in actions:
        # A single action can animate both the camera object and its lens.
        # action.fcurves would visit the first slot only (Blender 4.5).
        curves=(fc for layer in action.layers for strip in layer.strips
                for bag in strip.channelbags for fc in bag.fcurves)
        for curve in curves:
            k=curve.keyframe_points
            if not k:continue
            points+=len(k)
            props={}
            for field in ('co','handle_left','handle_right'):
                v=np.empty(2*len(k),dtype=np.float32)
                k.foreach_get(field,v)
                v[::2]=2*v[::2]-1
                props[field]=v
            for field,v in props.items():k.foreach_set(field,v)
        action.update_tag()
    return points

def acquire(d,template):
    lo,hi=2*d['first']-1,d['last']*2
    name,channel=d['name'],d['channel']
    if d['take']==d['first']:
        part=ROOT/d['folder']/'project'
        entries=json.loads((part/(d['chapter']+'.json')).read_text())
        entry=next(o for o in entries if o['start']==d['take'])
        file=part/entry['file']
        assert file.is_file(),file
        print('Appending',name,file.name,flush=True)
        before=set(bpy.data.actions)
        with bpy.data.libraries.load(str(file.resolve()),link=False) as (src,tgt):
            assert len(src.scenes)==1
            tgt.scenes=src.scenes[:]
        s,=tgt.scenes
        if d['take']==4201:
            assert s.get('last_bead_axis') and s.get('stride7') and s.get('v7_finishing') and s.get('interlace8') and s.get('bead8') and s.get('calmer_flask_v8')
            assert any(o.get('continuous_profile') for o in s.objects)
        if s.sequence_editor:s.sequence_editor_clear()
        assert s.camera and s.render.fps in (30,60)
        if s.render.fps==30:
            assert s.frame_start==d['first']
            keys=native_rate(set(bpy.data.actions)-before)
            print(' Converted',keys,'keys, all slots',flush=True)
            for mk in list(s.timeline_markers):mk.frame=mk.frame*2-1
        else:assert s.frame_start==lo
        template[d['take']]=(s,[(mk.name,mk.frame,mk.camera) for mk in s.timeline_markers])
        s['source_file']=file.name
        composite(s)
    else:
        base,_=template[d['take']]
        s=base.copy()
        assert s.camera==base.camera
        if s.use_nodes:
            for n in s.node_tree.nodes:
                if n.type=='R_LAYERS':n.scene=s
    s.name=name
    s['section']=d['folder']
    s['exposure_table']=d['folder']+'/'+d['chapter']
    s['chapter']=d['chapter']
    s['shot_file']=f"{d['first']:04}_"+s['chapter']+'_'+name.split('   ')[1].replace(' ','_')+'.blend'
    s['long_take_start']=d['take']*2-1
    s['long_take_end']=max(k['last']*2 for k in shots if k['take']==d['take'])
    s.frame_start=1;s.frame_end=hi;s.frame_start=lo
    r=s.render
    r.engine='CYCLES';r.fps=60;r.fps_base=1.;s['display_rate']=60
    r.resolution_x=1440;r.resolution_y=1080;r.resolution_percentage=100
    r.use_sequencer=False;r.use_motion_blur=False
    r.threads_mode='FIXED';r.threads=4;r.dither_intensity=0.
    r.filepath='//../renders/'+s['shot_file'][:-6]+'/'
    s.cycles.device='CPU'
    flat(s.display.shading)
    s.frame_set((lo+hi)//2)
    assert (s.frame_start,s.frame_end)==(lo,hi)
    for mk in list(s.timeline_markers):s.timeline_markers.remove(mk)
    for label,dest,cam in template[d['take']][1]:
        if lo<=dest<=hi:
            marker=s.timeline_markers.new(label,frame=dest)
            if cam:marker.camera=cam
    s.timeline_markers.new(name,frame=lo)
    strip=editor.strips.new_scene(name,s,channel,lo)
    strip.scene_camera=s.camera;strip.scene_input='CAMERA'
    strip.blend_type='REPLACE';strip.color_tag=TAGS[channel-2];strip.select=False
    assert (strip.frame_final_start,strip.frame_final_end)==(lo,hi+1)
    master.timeline_markers.new(name,frame=lo)

def layout():
    # The Layout tab opens on the edit. The Modeling tab is set up for shot work.
    bpy.context.workspace.name='01 Edit'
    for ws in bpy.data.workspaces:
        if ws.name == 'Modeling':
            ws.name = '02 Camera'
        for screen in ws.screens:
            for area in screen.areas:
                if area.type != 'VIEW_3D': continue
                if ws == bpy.context.workspace:
                    area.type = 'SEQUENCE_EDITOR'
                    sp = area.spaces.active
                    sp.view_type = 'SEQUENCER_PREVIEW'
                    sp.show_region_ui = False
                    sp.show_region_toolbar = False
                    sp.use_zoom_to_fit = True
                    sp.show_region_channels = True
                    sp.timeline_overlay.show_strip_name = True
                    sp.timeline_overlay.show_strip_duration = False
                    sp.timeline_overlay.show_strip_source = False
                    sp.timeline_overlay.show_thumbnails = False
                    sp.timeline_overlay.waveform_display_type = 'ALL_WAVEFORMS'
                    region = next(x for x in area.regions if x.type == 'WINDOW')
                    with bpy.context.temp_override(area=area,region=region):
                        if bpy.ops.sequencer.view_all.poll():
                            bpy.ops.sequencer.view_all()
                elif ws.name == '02 Camera':
                    sp = area.spaces.active
                    sp.overlay.show_overlays = False
                    sp.region_3d.view_perspective='CAMERA'
                    sp.region_3d.view_camera_zoom=12
                    sp.shading.color_type='RANDOM'
                    sp.shading.show_cavity=True
                    sp.clip_start=.001


def main():
    global shots,master,editor
    starttime = time.perf_counter()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    master = bpy.context.scene
    master.name = '00   Bad Apple!!   •   v8'
    master.frame_start = 1
    master.frame_end = 13146
    master.view_settings.view_transform = 'Raw'
    master.view_settings.look = 'None'
    master.sync_mode = 'FRAME_DROP'
    master.use_audio = False
    master.sequencer_colorspace_settings.name = 'Linear Rec.709'
    r = master.render
    r.engine = 'CYCLES'
    r.fps = 60
    r.fps_base = 1
    r.resolution_x = 1440
    r.resolution_y = 1080
    r.resolution_percentage = 100
    r.threads_mode = 'FIXED'
    r.threads = 4
    r.dither_intensity = 0
    r.use_sequencer = True
    r.sequencer_gl_preview = 'SOLID'
    r.use_sequencer_override_scene_strip = False
    r.filepath = '//../renders/master/'
    flat(master.display.shading)
    editor = master.sequence_editor_create()
    # Keep the first channel free. Local audio is handled by audio.sh.
    editor.channels[1].name = 'Add local audio'
    for ch,label in enumerate(('Overture','Scarlet','Lunar','Autumn','Finale'),2):editor.channels[ch].name=label
    shots=json.loads((ROOT/'notes/edit.json').read_text())
    source={}
    last=0;lines=[]
    for d in shots:
        if '--partial' in sys.argv and d['first']>=4201:break
        assert last+1==d['first']
        acquire(d,source)
        last=d['last']
        lines.append(f"{d['first']*2-1:05} – {d['last']*2:05}     {d['name']}")
    if '--partial' not in sys.argv:assert last==6573 and len(lines)==42
    for lib in list(bpy.data.libraries):
        assert not lib.users_id,lib.filepath
        bpy.data.libraries.remove(lib)
    for text in list(bpy.data.texts):bpy.data.texts.remove(text)
    assert not bpy.data.movieclips and not any(i.source in ('FILE','MOVIE','SEQUENCE') for i in bpy.data.images)
    guide=bpy.data.texts.new('00 Read me • 整片说明')
    guide.write("""Bad Apple!!    /    v8
1440 × 1080    60 fps    1–13146

Silent edition. Use audio.sh with a local track to make a separate edit with sound.
总场景 00 由 42 个场景条组成。此版本不附音乐，可在通道 1 自行导入。
01 Edit 工作区平铺剪辑。选择 02 Camera 后，可从场景菜单进入任一镜头。
修改前建议另存。连续镜头共享对象、材质、形态键和摄影机。各段起止见下。
原生渲染有反相、光晕和柔焦。发行版使用三维深度渲染器和离散曝光。
需要精确复现发行效果，请在工程根目录运行 print.sh。详见 README.md。

v8 只改四项，进入相应场景可检查关键帧和形态键。
30 轻颠葫芦与握持　34–35 液珠沿末端收细后脱离
37–38 两掌弯曲成环，指隙由三角变圆，外侧两块沿切线展开。
验证片第 09 段是树下两人，第 10 段是花瓣成舟及绕船。

"""+'\n'.join(lines))
    notes=bpy.data.texts.new('01 Cue list • 逐项查找')
    notes.write("v8 · 60 fps · 对照审片网页的 4 个时间范围\n\n")
    for number,(first,end,title) in enumerate(json.loads((ROOT/'notes/cues.json').read_text()),1):
        names=[d['name'].split('   ')[0] for d in shots if d['first']*2-1<=end and d['last']*2>=first]
        notes.write(f'{number:02d}    {first:05d} – {end:05d}    {title}    {" / ".join(names)}\n')
    master['shared_takes']=True
    master.frame_set(7533)
    layout()
    path='.cache/partial.blend' if '--partial' in sys.argv else 'project/Bad_Apple_Master.blend'
    if '--out' in sys.argv:path=sys.argv[sys.argv.index('--out')+1]
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/path),compress=True,relative_remap=False)
    print('Saved v8',len(lines),last*2,len(bpy.data.objects),'objects',len(source),'takes')
if __name__=='__main__':main()
