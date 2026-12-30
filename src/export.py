"""Bakes the shading of corners and gaps into the vertices and writes the model files. python3 export.py [file ...]"""
import sys, importlib, json, struct, subprocess, time, base64, os
import numpy as np
from geo import *
from mats import MATS, rgba
from embreex import rtcore_scene as rs_
from embreex.mesh_construction import TriangleMesh

F32 = np.float32; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
import engine, bay, body, chassis, wheels, cabin, shop, drums
FILES = {'base': Parts({**engine.P, **bay.P}), 'chassis': chassis.P, 'body': body.P, 'wheels': wheels.P, 'cabin': cabin.P, 'shop': shop.P, 'drums': drums.P}
INSIDE = {'engineIn': 'engine_in', 'transIn': 'trans_in', 'driveIn': 'drive_in', 'transferIn': 'transfer_in', 'frontIn': 'axles_in.FRONT', 'rearIn': 'axles_in.REAR', 'steerIn': 'steer_in', 'brakeFrontIn': 'brake_in.FRONT', 'brakeRearIn': 'brake_in.REAR'}       # the view inside: file, and the module (or what in it) that has P, KIT and RIG. Loaded by the app only when it is asked for
LONG = {**{k: 48 for k in INSIDE}, 'base': 70, 'chassis': 95, 'body': 160, 'wheels': 200, 'cabin': 120, 'shop': 200, 'drums': 95}
NEVER = {'tensioner_pin', 'oil_drain_plug', 'obd_jumper', 'drain_valve_clip'}                      # not on the truck, or in another part's place
BRAKES = {*[n + s for s in ('', '_r') for n in ('front_rotor', 'front_caliper', 'front_caliper_bolts', 'front_caliper_join_bolts', 'front_bleeder', 'front_pads', 'front_pad_shims', 'front_pad_pins', 'front_pad_clip', 'front_pad_spring')], *drums.P}          # only seen with the wheels and drums off
OFF = {'hood', 'hood_insulation', 'hood_prop', 'skid_front', 'skid_rear', 'skid_front_bolts', 'skid_rear_bolts', 'glove_box', 'glove_box_tray', 'glove_box_cover', 'oil_filter_cap', 'wheel_front', 'wheel_front_r', 'wheel_rear', 'wheel_rear_r', 'spare_wheel', 'rear_drum', 'rear_drum_r', 'apron_seal', 'apron_seal_r', 'air_box_lid', 'headliner', *BRAKES}   # comes off for work: must not leave its shadow behind
CLEAR = {k for k, v in MATS.items() if len(v) > 3}


class Shade:
    def __init__(s, meshes):
        V, F, o = [], [], 0
        for m in meshes:
            if m.mat in CLEAR: continue
            V.append(m.v); F.append(m.f + o); o += len(m.v)
        s.sc = rs_.EmbreeScene(); s.m = TriangleMesh(s.sc, np.concatenate(V).astype(F32), np.concatenate(F).astype(np.int32))

    def ao(s, v, n, k=36, near=55, far=240):
        rng = np.random.default_rng(7); a, b = np.zeros(len(v)), np.zeros(len(v)); o = (v + n * .9).astype(F32); t = np.arange(k) + .5; z = 1 - 2 * t / k; ph = t * 2.399963; dirs = np.stack([np.cos(ph) * np.sqrt(1 - z * z), np.sin(ph) * np.sqrt(1 - z * z), z], 1)
        for d in dirs:
            q = unit(d + n * 1.001).astype(F32); a += s.sc.run(o, q, dists=np.full(len(v), near, F32), query='OCCLUDED') == 0; b += s.sc.run(o, q, dists=np.full(len(v), far, F32), query='OCCLUDED') == 0
        r = 1 - (.45 * a + .55 * b) / k; return np.clip(.12 + .88 * r ** 1.15, 0, 1)


SMALL = {'lugs_front', 'lugs_rear'}
def glb(name, parts, ao, twosided=False):          # ao(object, points, normals): how much light gets there
    bins, views, accs, meshes, nodes, mats, mi, info = [], [], [], [], [], [], {}, {}; off = 0
    def buf(a, target):
        nonlocal off
        b = a.tobytes(); b += b'\0' * (-len(b) % 4); bins.append(b); views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(b), 'target': target}); off += len(b); return len(views) - 1
    tot = 0; prims = 0
    for n, ms in parts.items():
        by = {}
        for m in ms:
            if len(m.f): by.setdefault(m.mat, []).append(m)
        pr = []; lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for mat, L in by.items():
            V, N, F, o = [], [], [], 0
            for m in L:
                if LONG[name]: m = split_long(m, LONG[name])
                v, nn, f = corners(m); V.append(v); N.append(nn); F.append(f + o); o += len(v)
            v, nn, f = np.concatenate(V), np.concatenate(N), np.concatenate(F); c = np.ones(len(v)) if mat in CLEAR else ao(n, v, nn); q = np.round(c * 255).astype(np.uint8); col = np.stack([q, q, q, np.full(len(q), 255, np.uint8)], 1); p = (v / 100).astype(F32); lo, hi = np.minimum(lo, p.min(0)), np.maximum(hi, p.max(0)); i = f.astype(np.uint32).reshape(-1); tot += len(f); prims += 1
            if mat not in mi:
                r = rgba(mat); q_ = MATS[mat]; mi[mat] = len(mats); d = {'name': mat, 'pbrMetallicRoughness': {'baseColorFactor': [round(x, 5) for x in r], 'metallicFactor': q_[1], 'roughnessFactor': q_[2]}}
                if len(q_) > 3: d['alphaMode'] = 'BLEND'
                if twosided: d['doubleSided'] = True
                mats.append(d)
            k = len(accs); accs += [{'bufferView': buf(p, 34962), 'componentType': 5126, 'count': len(p), 'type': 'VEC3', 'min': p.min(0).tolist(), 'max': p.max(0).tolist()}, {'bufferView': buf(nn.astype(F32), 34962), 'componentType': 5126, 'count': len(p), 'type': 'VEC3'}, {'bufferView': buf(col, 34962), 'componentType': 5121, 'normalized': True, 'count': len(p), 'type': 'VEC4'}, {'bufferView': buf(i, 34963), 'componentType': 5125, 'count': len(i), 'type': 'SCALAR'}]; pr.append({'attributes': {'POSITION': k, 'NORMAL': k + 1, 'COLOR_0': k + 2}, 'indices': k + 3, 'material': mi[mat]})
        meshes.append({'name': n, 'primitives': pr}); nodes.append({'name': n, 'mesh': len(meshes) - 1}); info[n] = {'at': [round(float(x), 3) for x in (lo + hi) / 2], 'size': [round(float(x), 3) for x in hi - lo]}
    doc = {'asset': {'version': '2.0', 'generator': 'tacoma-garage'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': meshes, 'materials': mats, 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': off}]}; j = json.dumps(doc).encode(); j += b' ' * (-len(j) % 4); b = b''.join(bins); raw = f'{OUT}/{name}.raw.glb'
    with open(raw, 'wb') as h: h.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(b), b'BIN\0') + b)
    subprocess.run([f'{HERE}/node_modules/.bin/gltfpack', '-i', raw, '-o', f'{OUT}/{name}.glb', '-kn', '-km', '-cc', '-vp', '16', '-vn', '9', '-vc', '8', *(['-si', '0.55', '-se', '0.0006'] if name in ('base', 'chassis', 'cabin', 'drums') else ['-si', '0.6', '-se', '0.0005'] if name in INSIDE else [])], check=True, stdout=subprocess.DEVNULL); d = open(f'{OUT}/{name}.glb', 'rb').read(); open(f'{OUT}/{name}.glb.txt', 'wb').write(base64.b64encode(d)); print(f'{name:8} {len(nodes):4} objects {prims:4} pieces {tot:7} triangles, {len(b)/1e6:6.1f} MB raw, {len(d)/1e6:5.2f} MB packed'); return info


def truck(skip): return Shade([m for fn, ps in FILES.items() if fn != 'shop' for n, ms in ps.items() if n not in NEVER and n not in skip for m in ms])
def inside(name, info):
    """housings shade only housings, drums only drums, and the rest only itself: whoever looks inside has opened them. Shapes that are there several times shade themselves"""
    mod, *sub = INSIDE[name].split('.'); m = importlib.import_module(mod); m = getattr(m, sub[0]) if sub else m
    if 'copy' in m.RIG: every = {n: q for f in info.values() for n, q in f.items()}; return m, {n: every[l[0]] for n, l in m.RIG['copy'].items()}          # made of copies: no 3D file
    layer = {n: 1 if k in m.RIG.get('whole', ()) else 0 for k, l in m.RIG['cut'].items() for n in l}; of = lambda n: layer.get(n, 2)
    by = [Shade([q for n, ms in m.P.items() if of(n) == i for q in ms]) if i != 1 or 1 in layer.values() else None for i in range(3)]; own = {n: Shade(ms) for n, ms in m.KIT.items()}
    ao = lambda n, v, nn: (own.get(n) or by[of(n)]).ao(v, nn, near=16, far=55)
    return m, glb(name, {**m.P, **m.KIT}, ao)


if __name__ == '__main__':
    t = time.time(); want = sys.argv[1:] or [*FILES, *INSIDE]; info = json.load(open(f'{OUT}/info.json')) if os.path.exists(f'{OUT}/info.json') else {}; rigs = json.load(open(f'{OUT}/inside.json')) if os.path.exists(f'{OUT}/inside.json') else {}
    if set(want) & set(FILES): on, off, bare = truck(OFF), truck({'hood_prop'}), truck({n for n in OFF if n not in BRAKES} | {n for n in BRAKES if n.startswith('rear_drum')})
    for f in want:
        if f in FILES: info[f] = glb(f, FILES[f], lambda n, v, nn: (bare if n in BRAKES else off if n in OFF or f == 'body' else on).ao(v, nn), f == 'body')
        else: m, info[f] = inside(f, info); rigs[f] = m.RIG
    json.dump(info, open(f'{OUT}/info.json', 'w')); json.dump({'poses': shop.POSES, 'stands': shop.STANDS}, open(f'{OUT}/shop.json', 'w')); json.dump(rigs, open(f'{OUT}/inside.json', 'w')); print(round(time.time() - t), 's')
