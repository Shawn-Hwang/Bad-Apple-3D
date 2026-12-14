"""Make or check silent, relocatable copies of the authored v8 Blender files.

Run with Blender 4.5 on Linux x86-64 and zstd on PATH. Use a separate output
directory. The optional ZIP supplies a list of filenames only.

blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 \
    -P tools/clean_blends.py -- --source . --output ../public-copy
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 \
    -P tools/clean_blends.py -- --source ../public-copy --verify
"""
import argparse
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import bpy


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_blend(file):
    with file.open('rb') as stream:
        header = stream.read(12)
    if header.startswith(b'BLENDER'):
        return file.read_bytes()
    return subprocess.check_output(['zstd', '-dcq', str(file)])


def blocks(raw):
    """Read BHead boundaries from a known 64-bit, little-endian Blender version."""
    require(raw[:12] == b'BLENDER-v405', 'Expected a Blender 4.5 x64 file')
    offset = 12
    while offset + 24 <= len(raw):
        code, size, _, schema, count = struct.unpack_from('<4sIQII', raw, offset)
        offset += 24
        require(offset + size <= len(raw), 'Truncated Blender file')
        if code == b'ENDB':
            return
        yield code, offset, size, schema, count
        offset += size
    raise ValueError('No ENDB block')


def reset_path_storage(raw, src, inventory):
    """Clear remembered UI paths and weak append origins before Blender opens a copy.

    File browser history and the last VSE audio folder can survive RNA edits.
    Even after a path becomes shorter, old bytes can remain past the NUL.
    Only replace these fixed-width DATA fields in the v8 production schema.
    Blender itself removes all sound strips and datablocks, then saves the result.
    """
    dna = raw.rfind(b'SDNANAME')
    require(dna >= 0, 'No DNA in file')
    # Reject unfamiliar SDNA layouts before changing fixed-size path fields.
    names = raw[dna + 12:].split(b'\0', struct.unpack_from('<I', raw, dna+8)[0])
    pos = raw.index(b'TYPE', dna)
    types = raw[pos + 8:].split(b'\0', struct.unpack_from('<I', raw, pos+4)[0])
    pos = raw.index(b'STRC', pos)
    num = struct.unpack_from('<I', raw, pos + 4)[0]
    pos += 8
    shape = {}
    for idx in range(num):
        ti, n = struct.unpack_from('<HH', raw, pos)
        pos += 4
        shape[idx] = (types[ti], [names[struct.unpack_from('<H', raw, pos+4*j+2)[0]]
                                  for j in range(n)])
        pos += 4*n
    edits = {}
    for code, start, size, schema, count in blocks(raw):
        if code != b'DATA':
            continue
        name, fields = shape[schema]
        if name == b'FileSelectParams':
            require(size == 2088 and count == 1 and fields[:2] == [b'title[96]', b'dir[1090]'],
                    'Unexpected file browser layout')
            raw[start+96:start+1186] = b'//'.ljust(1090, b'\0')
        elif name == b'Editing':
            require(size == 3248 and count == 1 and fields[7:9] ==
                    [b'act_imagedir[1024]', b'act_sounddir[1024]'], 'Unexpected edit layout')
            raw[start+80:start+2128] = bytes(2048)
        elif name == b'LibraryWeakReference':
            require(size == 1092 and count == 1 and fields[0] == b'library_filepath[1024]',
                    'Unexpected weak reference layout')
            path = bytes(raw[start:start+1024]).partition(b'\0')[0]
            if path not in edits:
                basename = Path(os.fsdecode(path)).name
                candidates = [x for x in inventory if x.name == basename]
                # Some earlier working files also have an archived copy.
                candidates = [x for x in candidates if 'originals' not in x.parts] or candidates
                require(len(candidates) == 1, f'Cannot resolve weak reference {basename}')
                rel = os.path.relpath(candidates[0], src.parent)
                field = b'//' + os.fsencode(rel)
                require(len(field) < 1024, 'Reference path too long')
                edits[path] = field.ljust(1024, b'\0')
            raw[start:start+1024] = edits[path]


def remove_audio():
    prior = [snd.packed_file.size if snd.packed_file else 0 for snd in bpy.data.sounds]
    for scene in bpy.data.scenes:
        ed = scene.sequence_editor
        if ed is None:
            continue
        for strip in list(ed.strips):
            if strip.type == 'SOUND':
                ed.strips.remove(strip)
        if ed.strips and ed.channels[1].name == 'Original AAC':
            ed.channels[1].name = 'Local audio (optional)'
        if not ed.strips and prior:
            scene.sequence_editor_clear()
    for snd in list(bpy.data.sounds):
        bpy.data.sounds.remove(snd, do_unlink=True)
    for txt in bpy.data.texts:
        before = txt.as_string()
        after = before.replace('总场景 00 由 42 个场景条和打包的原音乐组成。首幅图像比音频晚 33 毫秒。',
                               '总场景 00 含 42 个场景条。公开版不含音轨。自备音频可从第 −1 帧开始。\n'
                               '42 scene strips. No soundtrack is included. For a local track, use channel 1 at frame −1.')
        after = after.replace('时间轴已对齐内嵌七秒音乐。', '公开版不含音乐。')
        after = after.replace('对照审片网页的 4 个时间范围', '精修的 4 个时间范围')
        if after != before:
            txt.from_string(after)
    return prior


def snapshot():
    return dict(objects=len(bpy.data.objects), actions=len(bpy.data.actions),
                shape_keys=len(bpy.data.shape_keys), cameras=len(bpy.data.cameras),
                scenes=len(bpy.data.scenes), workspaces=sorted(s.name for s in bpy.data.workspaces),
                cuts=sum(s.sequence_editor is not None and
                         sum(t.type == 'SCENE' for t in s.sequence_editor.strips) for s in bpy.data.scenes))


def audit(path, forbidden):
    require(not bpy.data.sounds and not bpy.data.movieclips and not bpy.data.libraries,
            'Unexpected sound, clip or linked library')
    require(not any(i.source in {'FILE', 'MOVIE', 'SEQUENCE'} for i in bpy.data.images),
            'External or embedded image')
    require(not any(s.type != 'SCENE' for scene in bpy.data.scenes if scene.sequence_editor
                    for s in scene.sequence_editor.strips_all), 'Non-scene VSE strip')
    require(all(p.startswith('//') and p.endswith('.blend') for p in bpy.utils.blend_paths()),
            'Unexpected non-relative dependency')
    require(all(s.render.filepath.startswith('//') for s in bpy.data.scenes), 'Non-relative output')
    raw = read_blend(path)
    for token in forbidden:
        require(token not in raw, f'Unexpected byte signature #{forbidden.index(token)+1}')
    return snapshot()


def open_file(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=True, use_scripts=False)


def publish(file, destination, files, forbidden):
    require(not destination.exists(), f'Would overwrite {destination.name}')
    destination.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=destination.parent) as folder:
        tmp = Path(folder)
        work = tmp / 'input.blend'
        raw = bytearray(read_blend(file))
        reset_path_storage(raw, file, files)
        work.write_bytes(raw)
        del raw
        open_file(work)
        before = snapshot()
        packed = remove_audio()
        # Some archived takes contain alternative animation without a live user.
        # Blender would otherwise discard these actions on the next save.
        for action in bpy.data.actions:
            if action.users == 0:
                action.use_fake_user = True
        bpy.context.preferences.filepaths.save_version = 0
        out = tmp / 'silent.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False)
        open_file(out)
        after = audit(out, forbidden)
        require(after == before, f'Unexpected changes after reopening {file.name}: {before} / {after}')
        out.rename(destination)
    return dict(after, removed_tracks=len(packed), removed_audio_bytes=sum(packed))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source', type=Path, required=True)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--output', type=Path)
    mode.add_argument('--verify', action='store_true')
    ap.add_argument('--inventory-zip', type=Path, help='Names only, rooted at v8/')
    ap.add_argument('--only', nargs='+', help='Only process these relative paths')
    ap.add_argument('--exclude', nargs='+', help='Skip these relative paths')
    ap.add_argument('--report', type=Path)
    ap.add_argument('--forbid', action='append', default=[], help='Additional private string to check')
    args = ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    source = args.source.resolve()
    if args.inventory_zip:
        with ZipFile(args.inventory_zip) as archive:
            rels = [Path(i).relative_to('v8') for i in archive.namelist() if i.endswith('.blend')]
    else:
        rels = [f.relative_to(source) for pat in ('project/*.blend', '*/project/*.blend',
                 'reprise/*/project/*.blend', 'flights/originals/*.blend') for f in source.glob(pat)]
    require(rels and len(rels) == len(set(rels)), 'Empty or duplicate file list')
    for rel in rels:
        require('..' not in rel.parts and not rel.is_absolute() and
                (source/rel).resolve().is_relative_to(source), 'Invalid path')
    files = [source/rel for rel in rels]
    forbidden = [b'/home/', b'/Users/', b'\\Users\\', b'/tmp/', b'.wav\0', b'.m4a\0', b'.mp4\0',
                 b'ftypM4A ', b'ftypisom', b'WAVEfmt ', b'OggS\x00', b'Original AAC']
    forbidden += [os.fsencode(s) for s in args.forbid if s]
    report = {}
    for rel in sorted(rels):
        if (args.only and str(rel) not in args.only) or str(rel) in (args.exclude or []):
            continue
        print('Processing', rel, flush=True)
        if args.verify:
            open_file(source/rel)
            stats = audit(source/rel, forbidden)
        else:
            stats = publish(source/rel, args.output.resolve()/rel, files, forbidden)
        report[str(rel)] = stats
        print('Verified', rel, json.dumps(stats), flush=True)
    require(report, 'No scenes selected')
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
