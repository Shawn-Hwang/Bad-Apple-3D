"""Assemble 40 independent, editable Blender scenes into one portable VSE project.
Run from the project root with Blender 4.5. This imports geometry and an audio-only
M4A file. There is no dependency on source footage, image sequences or Python at
playback. Rebuilding replaces this file, so keep hand edits in a separate copy.
"""
import json
from pathlib import Path
import re
import time, sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / 'project'
MASTER_FILE = DIR / 'Bad_Apple_Master.blend'
CHAPTERS = ('overture', 'scarlet', 'lunar', 'autumn', 'finale')
LABELS = ('Overture', 'Scarlet', 'Lunar', 'Autumn', 'Finale')
TAGS = ('COLOR_04','COLOR_01','COLOR_06','COLOR_03','COLOR_05')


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
            link_parameter(control, 'blur', soft.inputs['Size'], i)
        image = soft.outputs[0]
    connect(image, make('Composite','Print', 1375).inputs[0])


# In linked mode every continuous take has one set of real objects.
# Independent shot files remain available, including all handles.
GROUPS=((1,367,445,802,856),(1091,1231,1325,1481,1510),
        (1741,1884,1917,2126),(2356,2541,2773,2960,3325,3594,3753,3826,3962),
        (4201,4264,4422,4629,4655,4794,4832,5057,5230,5418,5656,5880,5985,6106,6285,6412,6466))
SHARED='--independent' not in sys.argv
take_scenes={}

def load_scene(d, name):
    path = DIR / d['file']
    start=d['start']
    template=next((g[0] for g in GROUPS if start in g),start) if SHARED else start
    print('Loading',name,'from',template,flush=True)
    if template==start:
        with bpy.data.libraries.load(str(path), link=False) as (source, target):
            assert len(source.scenes)==1,path
            target.scenes=source.scenes[:]
        scene,=target.scenes
        take_scenes[start]=scene
    else:
        scene=take_scenes[template].copy()
        scene.frame_start=1
        scene.frame_end=d['end']
        scene.frame_start=start
        scene.render.filepath='//../renders/'+path.stem+'/'
        scene.frame_set((start+d['end'])//2)
        scene.timeline_markers.new(name,frame=start)
        assert scene.camera==take_scenes[template].camera
        if scene.use_nodes:
            for n in scene.node_tree.nodes:
                if n.type=='R_LAYERS':n.scene=scene
    scene['source_take']=template
    scene['chapter']=d['file'].split('_')[1]
    scene.name = name
    scene["shot_file"]=d["file"]
    assert (scene.frame_start, scene.frame_end) == (d['start'],d['end']), (name,scene.frame_start,scene.frame_end)
    assert scene.camera and scene.camera.type == 'CAMERA'
    assert len(scene.objects)==d['objects']
    scene.render.engine = 'CYCLES'
    scene.render.use_sequencer = False
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 4
    scene.cycles.device = 'CPU'
    scene.render.dither_intensity = 0
    flat(scene.display.shading)
    if template==start:composite(scene)
    scene.render.fps=60
    scene.render.fps_base=1.
    scene.render.resolution_x=1440
    scene.render.resolution_y=1080
    scene.render.resolution_percentage=100
    scene['display_rate']=60
    scene.frame_end=2*d['end']
    scene.frame_start=2*start-1
    for attr in ('long_take_start','long_take_end'):
        if attr in scene.keys() and template==start:
            scene[attr]=2*scene[attr]-int(attr.endswith('start'))
    for m in list(scene.timeline_markers):scene.timeline_markers.remove(m)
    scene.timeline_markers.new(name,frame=scene.frame_start)
    return scene

def native_rate():
    # Affine change of time for all channels, including WORLD, camera,
    # constrained props and Key datablocks. Preserve asymmetric handles.
    import numpy as np
    points=0
    for action in bpy.data.actions:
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
    for scene in bpy.data.scenes:
        if 'shot_file' in scene.keys():
            scene.frame_set((scene.frame_start+scene.frame_end)//2)
    print('Retimed',points,'animation keys',flush=True)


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
    starttime = time.perf_counter()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    master = bpy.context.scene
    master.name = '00   Bad Apple!!   •   MASTER'
    master.frame_start = 1
    master.frame_end = 13146
    master.view_settings.view_transform = 'Raw'
    master.view_settings.look = 'None'
    master.sync_mode = 'AUDIO_SYNC'
    master.use_audio = True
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
    music = ROOT/'media/music.m4a'
    audio = editor.strips.new_sound('Bad Apple!!   •   AAC', str(music),1,-1)
    assert audio.frame_final_start==-1 and audio.frame_final_end>13146
    audio.sound.pack()
    assert audio.sound.packed_file and audio.sound.packed_file.size == music.stat().st_size
    audio.sound.filepath = '//../media/music.m4a'
    audio.sound.use_memory_cache = True
    audio.show_waveform = True
    audio.select = False
    editor.channels[1].name = 'Original AAC'
    index = 0
    last = 0
    manifest=[]
    for k,part in enumerate(CHAPTERS):
        cuts = json.loads((DIR/(part+'.json')).read_text())
        channel = k + 2
        editor.channels[channel].name = LABELS[k]
        master.timeline_markers.new(LABELS[k],frame=2*cuts[0]['start']-1)
        for d in cuts:
            index += 1
            title = re.sub(r'^\d+\s+', '', d['title'])
            name = f'{index:02}   {title}'
            shot = load_scene(d, name)
            assert d['start']==last+1, name
            strip = editor.strips.new_scene(name, shot, channel, 2*d['start']-1)
            strip.scene_camera = shot.camera
            strip.scene_input = 'CAMERA'
            strip.blend_type='REPLACE'
            strip.color_tag=TAGS[k]
            strip.select=False
            assert (strip.frame_final_start,strip.frame_final_end)==(2*d['start']-1,2*d['end']+1), name
            last = d['end']
            manifest.append(f"{2*d['start']-1:05} – {2*last:05}     {name}")
    assert last==6573 and index==40
    # Appending creates unused library handles. All ID blocks are now local.
    for lib in list(bpy.data.libraries):
        assert not lib.users_id, lib.filepath
        bpy.data.libraries.remove(lib)
    assert not bpy.data.libraries and not bpy.data.movieclips
    assert not any(im.source in ('FILE','MOVIE','SEQUENCE') for im in bpy.data.images)
    assert not any(o.library for o in bpy.data.objects)
    master['shared_takes']=SHARED
    native_rate()
    master.frame_set(489)
    layout()
    guide = bpy.data.texts.new('00 Read me • 整片说明')
    guide.write('''Bad Apple!!  /  Native Blender edit
1440 × 1080    60 fps    1–13146

00 为剪辑总场景。底轨打包了原始 AAC 音乐，起点第 -1 帧，第一幅图像位于第 1 帧。
打开 02 Camera 工作区并在场景菜单选择 01–40 可编辑各镜头。切回 00 和 01 Edit 查看剪辑。
默认使用实体预览，F12 按相机和材质渲染。总工程中的镜头均为本地数据，可单独复制和保存。
原生合成器提供反相、光晕和柔焦。外部渲染器的动态采样、火焰等特效会与此处有所不同。
要保留手工修改，请另存工程。再次运行 master.py 将按独立镜头文件重建此文件。

'''+ ('同一长镜头内的角色和相机共用数据。修改关键帧会同步影响这一组场景。\n' if SHARED else '各分镜对象独立编辑。\n') + '\n'.join(manifest)+'\n')
    if "--test" in sys.argv:
        out=ROOT/".cache/shared.blend"
    else:out=MASTER_FILE
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
    print(f"Master • {index} shots, {last*2} frames, {len(bpy.data.objects)} objects, {len(bpy.data.actions)} actions, {time.perf_counter()-starttime:.2f}s")


if __name__ == '__main__':
    main()
