"""Create a local listening copy. The soundtrack stays outside the .blend."""
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
target = root / "project/With_local_audio.blend"
if target.exists():
    raise FileExistsError(target)
bpy.ops.wm.open_mainfile(filepath=str(root / "project/Bad_Apple_Master.blend"),
                         load_ui=True, use_scripts=False)
scene = bpy.context.scene
editor = scene.sequence_editor
assert len(editor.strips) == 42 and not bpy.data.sounds and scene.render.fps == 60
strip = editor.strips.new_sound("Local soundtrack", str(root / "media/music.m4a"), 1, -1)
strip.sound.filepath = "//../media/music.m4a"
strip.show_waveform = True
strip.select = False
editor.channels[1].name = "Local soundtrack"
scene.use_audio = True
scene.sync_mode = "AUDIO_SYNC"
assert strip.frame_final_start == -1 and strip.frame_final_end > scene.frame_end
assert not strip.sound.packed_file
bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True, relative_remap=False, copy=True)
print("Saved", target.name, "with a relative audio link.")
