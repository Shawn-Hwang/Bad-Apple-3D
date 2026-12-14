"""Read-only v8 geometry checks for the released 60 Hz Blender edit.

Run from v8 with
    .tools/blender -b project/Bad_Apple_Master.blend -t 2 --factory-startup \
        --python-exit-code 1 -P src/measure8.py

No rendered frames, thumbnails, animation-building modules or external assets
are read. All mesh tests use evaluated vertices from the shot on the timeline.
The original 30 Hz frame F corresponds to master frame d = 2*F - 1.
"""
from itertools import combinations
import json
import math
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]


def one(items):
    matches = list(items)
    if len(matches) != 1:
        raise ValueError(f"Expected a unique object or scene. Found {matches!r}")
    return matches[0]


def find(items, prefix):
    return one(o for o in items if o.name == prefix or o.name.startswith(prefix + '.'))


def sample(first, last):
    return range(2*first - 1, 2*last)


def frame(d):
    """Always evaluate the actual edit scene, including across a cut."""
    s = one(sc for sc in bpy.data.scenes if sc.get('section') == 'closing'
            and sc.frame_start <= d <= sc.frame_end)
    assert s.render.fps == 60 and s.get('display_rate') == 60
    if s != bpy.context.scene:
        bpy.context.window.scene = s
    s.frame_set(d)
    bpy.context.view_layer.update()
    return s, bpy.context.evaluated_depsgraph_get()


def limits(values):
    return [round(float(x), 7) for x in (min(values), max(values))]


def max_step(values):
    return round(float(np.max(np.abs(np.diff(values)))), 7)


def gourd():
    """Measure the actual mouth and wrist relative to the performer stage."""
    rows = []
    for d in sample(4973, 5002):
        s, dg = frame(d)
        assert s.get('calmer_flask_v8')
        actor = find(s.objects, 'Suika • Root')
        vessel = find(s.objects, 'Hyotan')
        lip = find(vessel.children, 'Pour line • lip')
        # The first frame after a cut can leave RNA originals at the
        # previous take's transform. Always sample the evaluated graph.
        to_stage = actor.parent.evaluated_get(dg).matrix_world.inverted_safe()
        pose = to_stage @ vessel.evaluated_get(dg).matrix_world
        point = to_stage @ lip.evaluated_get(dg).matrix_world.translation
        hand = to_stage @ vessel.parent.evaluated_get(dg).matrix_world.translation
        up = pose.to_3x3() @ Vector((0, 0, 1))
        angle = math.degrees(math.atan2(up.x, up.z))
        error = (point - (pose @ Vector((0, 0, .454)))).length
        rows.append(dict(d=d, aperture_z_m=round(point.z, 7),
                         wrist_z_m=round(hand.z, 7), pitch_deg=round(angle, 5),
                         spout_error_m=round(error, 8)))
    hold = [r for r in rows if r['d'] <= 2*4992-1]
    z = [r['aperture_z_m'] for r in hold]
    wrist = [r['wrist_z_m'] for r in hold]
    pitch = [r['pitch_deg'] for r in hold]
    assert max_step(z) < .004 and max(z) - min(z) < .035
    assert max_step(pitch) < 1 and max(r['spout_error_m'] for r in rows) < 1.e-5
    return dict(hold_d=[hold[0]['d'], hold[-1]['d']], samples=len(hold),
                hold_lip_z_m=limits(z), hold_max_lip_step_m=max_step(z),
                hold_wrist_z_m=limits(wrist), hold_max_wrist_step_m=max_step(wrist),
                hold_pitch_deg=limits(pitch), hold_max_pitch_step_deg=max_step(pitch),
                reference_marks=[rows[i] for i in (0, 8, 26, 38, 52, 58)])


def tree(obj, dg):
    o = obj.evaluated_get(dg)
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices],
                              [tuple(p.vertices) for p in o.data.polygons])


def pearl():
    rows = []
    for d in sample(5874, 5885):
        s, dg = frame(d)
        assert s.get('bead8')
        drop = find(s.objects, 'Falling pearl')
        bead = one(o for o in drop.children if o.type == 'MESH')
        neck = find(s.objects, 'Surface tension')
        host = find(find(s.objects, 'Long arc').children, 'Crescent')
        src, bridge, ball = (tree(o, dg) for o in (host, neck, bead))
        upper = len(src.overlap(bridge))
        lower = len(bridge.overlap(ball))
        support = host.evaluated_get(dg)
        anchor = sum((support.matrix_world @ v.co for v in support.data.vertices[-12:]), Vector()) / 12
        drop = drop.evaluated_get(dg)
        neck = neck.evaluated_get(dg)
        horizontal = (drop.matrix_world.translation - anchor).xy.length
        gap = (neck.matrix_world @ Vector((0, 0, -1))).z - (
            drop.matrix_world.translation.z + drop.matrix_world.to_scale().z)
        rows.append(dict(d=d, anchor_bridge_pairs=upper, bridge_bead_pairs=lower,
                         lateral_error_m=round(horizontal, 9),
                         axial_clearance_m=round(gap, 8)))
    assert all(r['anchor_bridge_pairs'] for r in rows)
    assert all(bool(r['bridge_bead_pairs']) == (r['d'] < 11763) for r in rows)
    assert all((r['axial_clearance_m'] < 0) == (r['d'] < 11763) for r in rows)
    error = max(r['lateral_error_m'] for r in rows)
    assert error < 1.e-6
    return dict(max_lateral_error_m=error,
                last_attached_d=max(r['d'] for r in rows if r['bridge_bead_pairs']),
                first_detached_d=min(r['d'] for r in rows if not r['bridge_bead_pairs']),
                samples=rows)


class HandPart:
    """The authored flexion rings run from the distal end back to the root."""

    def __init__(self, obj, dg, camera):
        o = obj.evaluated_get(dg)
        m = o.data
        transform = camera.matrix_world.inverted_safe() @ o.matrix_world
        self.name = obj.name
        self.role = obj['fold8'].split('.')[0]
        self.vertices = np.array([tuple(transform @ v.co) for v in m.vertices], float)
        # Align the in-plane axes with the film gate, retaining full depth.
        self.vertices /= camera.data.ortho_scale
        self.faces = [tuple(f.vertices) for f in m.polygons]
        self.edges = np.array([tuple(e.vertices) for e in m.edges], int)
        self.ring = 24 if self.role in ('Wrist', 'Forearm') else 14
        assert len(self.vertices) % self.ring == 0

    def distal(self, portion):
        # Omit the base cap and shaft. An intersection confined to the thumb
        # root must never be reported as pad-to-metacarpal contact.
        nr = len(self.vertices) // self.ring
        upto = (math.ceil((nr-1) * portion) + 1) * self.ring
        faces = [p for p in self.faces if max(p) < upto]
        return BVHTree.FromPolygons(self.vertices.tolist(), faces)


# Radial visibility probes, centred in the clear part of each hand. Work on
# the mesh itself, with no access to output pixels or the reference footage.
N = 72
PHI = np.arange(N) * (math.tau/N)
RAY = np.column_stack((np.cos(PHI), np.sin(PHI)))
TRIPLES = np.array(list(combinations(range(N), 3)), int).T


def aperture(parts):
    """A bounded region clear along the view axis through the seven solids.

    Use depth rays to locate an enclosed, unoccluded gap. Measure its radial
    support by intersections with actual mesh edges. A three-point area ratio
    near 1 corresponds to a triangle, about .414 to a circular opening.
    """
    verts = []
    faces = []
    edges = []
    labels = []
    for role, part in parts.items():
        off = len(verts)
        verts.extend(part.vertices.tolist())
        faces.extend(tuple(i+off for i in p) for p in part.faces)
        edges.append(off + part.edges)
        labels.extend([role] * len(part.edges))
    body = BVHTree.FromPolygons(verts, faces)
    verts = np.asarray(verts)
    front = float(verts[:, 2].max() + 1)

    def clear(x, y):
        return body.ray_cast((x, y, front), (0, 0, -1))[0] is None

    # The aperture sits between the arch and the pad. Starting with their
    # common neighbourhood also excludes any exterior gap near the sleeve.
    box = np.concatenate([parts[k].vertices[:, :2] for k in ('Thumb', 'Wrist')])
    lo = box.min(axis=0)-.02
    hi = box.max(axis=0)+.02
    axes = [np.linspace(l, h, 39) for l, h in zip(lo, hi)]
    air = {(i, j) for i, x in enumerate(axes[0]) for j, y in enumerate(axes[1])
           if clear(float(x), float(y))}
    islands = []
    while air:
        stack = [air.pop()]
        cells = []
        exterior = False
        while stack:
            i, j = stack.pop()
            cells.append((i, j))
            if i in (0, 38) or j in (0, 38):
                exterior = True
            for pt in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
                if pt in air:
                    air.remove(pt)
                    stack.append(pt)
        if not exterior and len(cells) >= 4:
            islands.append(np.asarray(cells))
    if not islands:
        return None
    pts = max(islands, key=len)
    i, j = pts[np.argmin(np.sum((pts - pts.mean(axis=0))**2, axis=1))]
    xy = np.array([axes[0][i], axes[1][j]])
    assert clear(*xy)
    # For each positive radial half-line, find the nearest crossing. Since
    # the centre is clear, the first crossed edge is a support of the gap.
    a, b = verts[np.concatenate(edges), :2].transpose(1, 0, 2) - xy
    distances = []
    boundary = {}
    for x, y in RAY:
        l = a[:, 0]*y-a[:, 1]*x
        r = b[:, 0]*y-b[:, 1]*x
        k = np.flatnonzero((l > 0) != (r > 0))
        t = (l[k]/(l[k]-r[k]))[:, None]
        hits = (a[k]+t*(b[k]-a[k])) @ (x, y)
        if not (hits > 0).any():
            return None
        hit = np.argmin(np.where(hits > 0, hits, np.inf))
        who = labels[k[hit]]
        boundary[who] = boundary.get(who, 0) + 1
        distances.append(hits[hit])
    points = np.asarray(distances)[:, None]*RAY
    i, j, k = TRIPLES
    u, v = points[j]-points[i], points[k]-points[i]
    largest = np.max(np.abs(u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0]))
    area2 = np.sum(np.asarray(distances)*np.roll(distances, 1))*math.sin(math.tau/N)
    return dict(area_pct_of_gate=round(float(area2/.015), 5),
                radius_pct_of_width=round(float(min(distances)*100), 5),
                triangle_area_fraction=round(float(largest/area2), 5),
                film_xy_from_top=[round(float(.5+xy[0]), 5), round(float(.5-xy[1]/.75), 5)],
                boundary_ray_counts=boundary)


def hands():
    rows = {'upper': [], 'lower': []}
    labels = {}
    fingers = ('Index', 'Middle', 'Ring', 'Little')
    for d in sample(6274, 6292):
        s, dg = frame(d)
        assert s.get('interlace8')
        camera = s.camera.evaluated_get(dg)
        assert camera.data.type == 'ORTHO'
        for sign, label in ((1, 'upper'), (-1, 'lower')):
            group = [o for o in s.objects if o.get('fold_side') == sign and o.get('fold8')]
            parts = {o['fold8'].split('.')[0]: HandPart(o, dg, camera) for o in group}
            assert len(parts) == 7
            # Centre Z close to zero to protect the precision of contact
            # queries at the extreme zoom setting of the original camera.
            z0 = parts['Wrist'].vertices[0, 2]
            for part in parts.values():
                part.vertices[:, 2] -= z0
            thumb, palm = parts['Thumb'], parts['Wrist']
            labels[label] = dict(pad=thumb.name, arch=palm.name,
                                 fingers={k: parts[k].name for k in fingers})
            pad, arch = thumb.distal(.33), palm.distal(.50)
            overlap = len(pad.overlap(arch))
            # Restrict both surfaces to the terminal quarter of their ring
            # sequence. The pad must meet the metacarpal arch there, and
            # remain clear of the ends of the four independently bent digits.
            tip = thumb.distal(.25)
            edge_pairs = len(tip.overlap(palm.distal(.25)))
            tip_pairs = {k: len(tip.overlap(parts[k].distal(.25))) for k in fingers}
            gap = aperture(parts)
            rows[label].append(dict(d=d, pad_arch_face_pairs=overlap,
                                    terminal_palm_edge_pairs=edge_pairs,
                                    terminal_fingertip_pairs=tip_pairs, aperture=gap))
    info = {}
    for label, seq in rows.items():
        # Allow the hand to close at F6284, F6284.5 or F6285. Determine
        # both events from the geometry without assuming they coincide.
        earlier = [r for r in seq if r['d'] < 2*6284-1]
        hold = [r for r in seq if r['d'] >= 2*6285-1]
        opening = hold
        contact_d = [r['d'] for r in seq if r['terminal_palm_edge_pairs']]
        # Ignore air between adjacent fingers. The angular probes must
        # reach the thumb and the palm to identify the relevant aperture.
        gap_d = [r['d'] for r in seq if r['aperture']
                 and {'Thumb', 'Wrist'} <= set(r['aperture']['boundary_ray_counts'])]
        early_contact = [r['d'] for r in earlier if r['d'] in contact_d]
        early_gap = [r['d'] for r in earlier if r['d'] in gap_d]
        timing = dict(preclosure_test_d=[earlier[0]['d'], earlier[-1]['d']],
                      permitted_closure_d=[2*6284-1, 2*6285-1],
                      last_separated_d=max((r['d'] for r in seq if r['d'] not in contact_d), default=None),
                      first_touch_d=min(contact_d, default=None),
                      first_touch_F=(min(contact_d)+1)/2 if contact_d else None,
                      first_aperture_d=min(gap_d, default=None),
                      first_aperture_F=(min(gap_d)+1)/2 if gap_d else None,
                      premature_contact_d=early_contact, premature_aperture_d=early_gap)
        print('Measured closure', label, timing, flush=True)
        missing = [r['d'] for r in hold if not r['pad_arch_face_pairs']]
        closed = [r['d'] for r in opening if not r['aperture']]
        assert not missing, (label, 'no pad/arch contact', missing)
        assert not closed, (label, 'no through gap', closed)
        for r in hold:
            assert r['terminal_palm_edge_pairs'] > 0, (label, 'pad misses palm edge', r['d'])
            assert not any(r['terminal_fingertip_pairs'].values()), (
                label, 'pad meets a fingertip', r['d'], r['terminal_fingertip_pairs'])
        terminal = dict(samples=len(hold),
                        min_palm_edge_pairs=min(r['terminal_palm_edge_pairs'] for r in hold),
                        max_fingertip_pairs={k: max(r['terminal_fingertip_pairs'][k] for r in hold)
                                             for k in fingers})
        ratios = [r['aperture']['triangle_area_fraction'] for r in opening]
        assert min(ratios) > .5, (label, 'weak triangular support', ratios)
        for r in opening:
            boundary = r['aperture']['boundary_ray_counts']
            assert boundary.get('Thumb', 0) and boundary.get('Wrist', 0), (label, r)
        info[label] = dict(objects=labels[label], timing=timing,
                           pad_contact_d=[min(contact_d), max(contact_d)],
                           sustained_contact_test_d=[hold[0]['d'], hold[-1]['d']],
                           min_intersecting_pairs=min(r['pad_arch_face_pairs'] for r in hold),
                           terminal_quarter=terminal,
                           triangle_test_d=[opening[0]['d'], opening[-1]['d']],
                           missing_contacts=missing, missing_gap=closed,
                           triangle_area_fraction_range=limits(ratios), samples=seq)
    return info


def fields():
    s, dg = frame(2*6304 - 1)
    items = [o for o in s.objects if o.get('cut') == 'Curved tangent, solid reverse']
    assert len(items) == 2
    result = {}
    for obj in items:
        m = obj.evaluated_get(dg).data
        bm = bmesh.new()
        bm.from_mesh(m)
        bm.verts.ensure_lookup_table()
        stack = [bm.verts[0]]
        found = set()
        while stack:
            v = stack.pop()
            if v not in found:
                found.add(v)
                stack.extend(e.other_vert(v) for e in v.link_edges)
        assert len(found) == len(bm.verts)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        chi = len(bm.verts)-len(bm.edges)+len(bm.faces)
        volume = abs(bm.calc_volume(signed=True))
        assert chi == 2 and volume > .001
        # The two shells are joined around the perimeter. Measure thickness
        # and the sweep from the inner to the outer end of one seam.
        layer = len(m.vertices)//2
        thick = [(m.vertices[i].co-m.vertices[i+layer].co).length for i in range(layer)]
        inner = m.vertices[0].co.xz
        outer = m.vertices[layer-129].co.xz
        turn = math.degrees(inner.angle(outer))
        assert min(thick) > .04 and turn > 45
        result[obj.name] = dict(connected_vertices=len(found), faces=len(bm.faces),
                                closed_manifold=True, euler=chi, local_volume=round(volume, 8),
                                local_thickness=limits(thick), seam_sweep_deg=round(turn, 5))
        bm.free()
    return result


def main():
    assert Path(bpy.data.filepath).resolve() == (ROOT/'project/Bad_Apple_Master.blend').resolve()
    data = dict(project=Path(bpy.data.filepath).name, fps=60, frame_origin=1,
                frame_map='d = 2*F - 1, where F counts the original 30 Hz frames from one.',
                geometry_scope='Each aperture is the physical opening through one seven-part '
                               'hand in isolation. The incoming rotating seal is excluded.',
                hand_method='BVH overlap of distal thumb and distal palm surfaces. '
                            'The separate terminal-quarter test compares the outermost 25% '
                            'of the thumb with the outermost 25% of the palm and each finger. '
                            'Each test includes the whole mesh ring at its cutoff. '
                            '72 geometric support probes compare three-point area with '
                            'the gap area. A circle yields about 0.414 and a triangle about 1.',
                gourd=gourd(), pearl=pearl(), hands=hands(), counterfields=fields())
    out = ROOT/'review/geometry.json'
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    for label, hand in data['hands'].items():
        timing = hand['timing']
        assert not timing['premature_contact_d'], (label, 'early thumb contact', timing)
        assert not timing['premature_aperture_d'], (label, 'early opening', timing)
    print('Read-only geometry checks passed', out, flush=True)


if __name__ == '__main__':
    main()
