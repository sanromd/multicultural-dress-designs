"""Build a 3D child mannequin (110 cm) wearing one design, render views, export a print mesh.

Run with Blender's Python module (bpy 5.0, Python 3.11):
    python blender/scene.py D4 --views front,side,back,top,twirl --samples 64
    python blender/scene.py D4 --print-only        # STL for 3D printing

Everything is procedural (no downloaded assets). Units: metres, z up, figure faces -y.
Garment surfaces are parametric shells offset from the body (raycast), not a cloth
simulation; folds are modelled analytically (see docs/decisions.md).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

SLUG = {"D1": "d1-dos-chinas", "D2": "d2-pampa-i-lowicz", "D3": "d3-wianek-tehuano", "D4": "d4-tres-patrias"}

# ------------------------------------------------------------------ body proportions (110 cm child)
H = 1.10
Z = dict(ankle=0.065, knee=0.30, hipj=0.545, waist=0.655, chest=0.765, shoulder=0.865, neck=0.885,
         chin=0.915, head=0.995, top=1.10)
SKIN_HEX = "#b07f5c"          # olive / light-tan skin, see docs/decisions.md
HAIR_HEX = "#4a2c1a"          # brown


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c) + (1.0,)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    return sc


# ------------------------------------------------------------------ mannequin (metaballs -> mesh)
ARM_ABDUCT = 17.0


def arm_axis(sx, abduct=ARM_ABDUCT):
    a = math.radians(abduct)
    sh = Vector((sx * 0.122, 0.004, Z["shoulder"] - 0.022))
    el = sh + Vector((sx * math.sin(a) * 0.185, 0.012, -math.cos(a) * 0.185))
    wr = el + Vector((sx * math.sin(a * 0.7) * 0.16, -0.022, -math.cos(a * 0.7) * 0.16))
    ha = wr + Vector((sx * 0.006, -0.008, -0.055))
    return sh, el, wr, ha


def _loft(name, rings, n=48, cap=True):
    """rings: list of (center Vector, axis Vector, a, b) -> tube mesh (elliptic sections)."""
    verts, faces = [], []
    for k, (c, ax, ra, rb) in enumerate(rings):
        ax = ax.normalized()
        ref = Vector((0, 1, 0)) if abs(ax.y) < 0.9 else Vector((1, 0, 0))
        e1 = ax.cross(ref).normalized()   # ~x
        e2 = ax.cross(e1).normalized()    # ~y
        for i in range(n):
            t = 2 * math.pi * i / n
            verts.append(c + e1 * (ra * math.cos(t)) + e2 * (rb * math.sin(t)))
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    if cap:
        verts.append(rings[0][0]); verts.append(rings[-1][0])
        c0, c1 = len(verts) - 2, len(verts) - 1
        last = (len(rings) - 1) * n
        for i in range(n):
            j = (i + 1) % n
            faces.append((j, i, c0))
            faces.append((last + i, last + j, c1))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def mannequin(arm_abduct_deg=ARM_ABDUCT):
    """Child mannequin at 110 cm built from lofted elliptic sections with the Ottobre
    girths (chest 60, waist 56, hip 64 cm), merged by voxel remesh and smoothed."""
    up = Vector((0, 0, 1))
    # torso rings: z, half-width a, half-depth b, y-offset (cm -> m)
    T = [(0.50, 10.8, 8.6, 0.6), (0.545, 11.8, 8.4, 0.6), (0.60, 11.4, 8.0, 0.4), (0.655, 10.0, 7.4, 0.2),
         (0.71, 10.4, 7.5, 0.0), (0.765, 11.0, 7.6, 0.0), (0.81, 11.6, 7.2, 0.2), (0.845, 12.6, 6.4, 0.5),
         (0.868, 9.0, 5.6, 0.6), (0.885, 4.9, 4.7, 0.8), (0.915, 4.6, 4.6, 1.0)]
    parts = [_loft("torso", [(Vector((0, y / 100, z)), up, a / 100, b / 100) for z, a, b, y in T])]
    # head (ellipsoid)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0.006, Z["head"]), segments=48, ring_count=24)
    hd = bpy.context.active_object
    hd.scale = (0.078, 0.088, 0.098)
    parts.append(hd)
    for sx in (-1, 1):
        sh, el, wr, ha = arm_axis(sx, arm_abduct_deg)
        d1, d2 = (el - sh), (wr - el)
        rings = []
        for t, r in ((0.0, 0.040), (0.15, 0.034), (0.55, 0.029), (1.0, 0.025)):
            rings.append((sh + d1 * t, d1, r, r))
        for t, r in ((0.15, 0.026), (0.5, 0.025), (1.0, 0.019)):
            rings.append((el + d2 * t, d2, r, r * 0.9))
        rings.append((wr + (ha - wr) * 0.5, ha - wr, 0.025, 0.013))
        rings.append((ha, ha - wr, 0.022, 0.012))
        rings.append((ha + (ha - wr).normalized() * 0.02, ha - wr, 0.012, 0.008))
        parts.append(_loft(f"arm{sx}", rings))
        hp = Vector((sx * 0.06, 0.006, Z["hipj"] + 0.02))
        kn = Vector((sx * 0.052, 0.0, Z["knee"]))
        an = Vector((sx * 0.048, 0.006, Z["ankle"]))
        rings = [(hp, kn - hp, 0.060, 0.058), (hp.lerp(kn, 0.4), kn - hp, 0.052, 0.050), (kn, kn - hp, 0.040, 0.039),
                 (kn.lerp(an, 0.3), an - kn, 0.041, 0.040), (kn.lerp(an, 0.75), an - kn, 0.030, 0.029), (an, an - kn, 0.025, 0.024)]
        parts.append(_loft(f"leg{sx}", rings))
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    body = bpy.context.active_object
    body.name = "body"
    rm = body.modifiers.new("rm", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = 0.004
    bpy.ops.object.modifier_apply(modifier="rm")
    sm = body.modifiers.new("smooth", "CORRECTIVE_SMOOTH")
    sm.factor, sm.iterations, sm.use_only_smooth = 0.8, 12, True
    bpy.ops.object.modifier_apply(modifier="smooth")
    sm = body.modifiers.new("smooth2", "SMOOTH"); sm.factor, sm.iterations = 0.6, 4
    bpy.ops.object.modifier_apply(modifier="smooth2")
    ob = body
    bpy.ops.object.shade_smooth()
    mat = principled("skin", srgb(SKIN_HEX), rough=0.5, sss=0.15)
    body.data.materials.append(mat)
    # shoes (Mary Jane style), dark red leather
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(sx * 0.049, -0.012, 0.028), segments=32, ring_count=16)
        s = bpy.context.active_object
        s.scale = (0.032, 0.062, 0.03)
        bpy.ops.object.shade_smooth()
        s.data.materials.append(principled("shoe", srgb("#5a1a1a"), rough=0.35, coat=0.4))
        s.name = f"shoe_{sx}"
    hair()
    return body


def hair():
    """Brown hair: a cap over the skull and a low bun (simple, readable at render scale)."""
    m = principled("hair", srgb(HAIR_HEX), rough=0.42, sheen=0.5)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0.012, Z["head"] + 0.012), segments=48, ring_count=24)
    cap = bpy.context.active_object
    cap.scale = (0.088 * 0.96, 0.094, 0.098)
    bm = bmesh.new(); bm.from_mesh(cap.data)
    kill = [v for v in bm.verts if (v.co.z < -0.15 and v.co.y < 0.2) or (v.co.z < 0.25 and v.co.y < -0.55)]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(cap.data); bm.free()
    sol = cap.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.008; sol.offset = 1.0
    bpy.ops.object.shade_smooth()
    cap.data.materials.append(m)
    cap.name = "hair_cap"
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.042, location=(0, 0.085, Z["head"] - 0.035), segments=32, ring_count=16)
    bun = bpy.context.active_object
    bun.scale = (1.0, 0.8, 0.9)
    bpy.ops.object.shade_smooth()
    bun.data.materials.append(m)
    bun.name = "hair_bun"


# ------------------------------------------------------------------ materials
def principled(name, col, rough=0.8, sheen=0.0, sss=0.0, coat=0.0, sheen_tint=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.35
    if sheen_tint:
        b.inputs["Sheen Tint"].default_value = sheen_tint
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Coat Weight"].default_value = coat
    return m


class Fabric:
    """Node-based fabric material with layered decals.

    layers: list of dicts
      cylinder decal: dict(img, mode='cyl', repeats_u, v0, v1)  (UV 'cyl' map: u=angle/2pi, v=t)
      planar decal:   dict(img, mode='plane', center=(x,z), size=(w,h), side=-1|1, flip=False)
      tiled base:     dict(img, mode='tile_cyl', repeats_u, repeats_v)
    """

    def __init__(self, name, base_hex, kind="cotton", tex_dir=""):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.tex_dir = tex_dir
        nt = self.nt
        self.bsdf = nt.nodes["Principled BSDF"]
        self.kind = kind
        self.col = nt.nodes.new("ShaderNodeRGB")
        self.col.outputs[0].default_value = srgb(base_hex)
        self.color_out = self.col.outputs[0]
        self.thread_mask = None
        b = self.bsdf
        rough = {"cotton": 0.85, "linen": 0.9, "velvet": 0.9, "wool": 0.95, "voile": 0.7}[kind]
        b.inputs["Roughness"].default_value = rough
        if kind == "velvet":
            b.inputs["Sheen Weight"].default_value = 1.0
            b.inputs["Sheen Roughness"].default_value = 0.3
        elif kind in ("cotton", "linen", "wool"):
            b.inputs["Sheen Weight"].default_value = 0.25
        if kind == "voile":
            b.inputs["Transmission Weight"].default_value = 0.15
        # weave bump
        tc = nt.nodes.new("ShaderNodeTexCoord")
        self.tc = tc
        noise = nt.nodes.new("ShaderNodeTexWave")
        noise.inputs["Scale"].default_value = {"linen": 900, "wool": 500, "velvet": 2000}.get(kind, 1400)
        noise.inputs["Distortion"].default_value = 2.0 if kind == "linen" else 0.4
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.12 if kind != "velvet" else 0.05
        bump.inputs["Distance"].default_value = 0.0004
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        self.bump = bump
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])

    def _img(self, fname, clip=True):
        n = self.nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(os.path.join(self.tex_dir, fname), check_existing=True)
        n.extension = "CLIP" if clip else "REPEAT"
        n.interpolation = "Cubic"
        return n

    def _uv(self, name):
        n = self.nt.nodes.new("ShaderNodeUVMap")
        n.uv_map = name
        return n

    def _math(self, op, a=None, b=None):
        n = self.nt.nodes.new("ShaderNodeMath")
        n.operation = op
        if a is not None:
            if isinstance(a, (int, float)):
                n.inputs[0].default_value = a
            else:
                self.nt.links.new(a, n.inputs[0])
        if b is not None:
            if isinstance(b, (int, float)):
                n.inputs[1].default_value = b
            else:
                self.nt.links.new(b, n.inputs[1])
        return n.outputs[0]

    def _vec(self, x, y):
        c = self.nt.nodes.new("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)):
                c.inputs[i].default_value = v
            else:
                self.nt.links.new(v, c.inputs[i])
        return c.outputs[0]

    def _sep(self, vec):
        s = self.nt.nodes.new("ShaderNodeSeparateXYZ")
        self.nt.links.new(vec, s.inputs[0])
        return s.outputs

    def add_cyl(self, fname, repeats_u, v0, v1, tile=False):
        """Decal band on a cylindrically unwrapped surface: u around (0..1), v waist->hem (0..1)."""
        uv = self._sep(self._uv("cyl").outputs[0])
        u = self._math("FRACT", self._math("MULTIPLY", uv[0], repeats_u))
        v = self._math("DIVIDE", self._math("SUBTRACT", uv[1], v0), (v1 - v0))
        if tile:
            v = self._math("FRACT", v)
        v = self._math("SUBTRACT", 1.0, v)  # image y up
        img = self._img(fname, clip=not tile)
        self.nt.links.new(self._vec(u, v), img.inputs[0])
        self._over(img)

    def add_plane(self, fname, center, size, side=-1, flip=False):
        """Planar decal on the front (side=-1, y<0) or back (side=+1) projected along y."""
        tc = self._sep(self.tc.outputs["Object"])
        x = self._math("SUBTRACT", tc[0], center[0] - size[0] / 2)
        x = self._math("DIVIDE", x, size[0])
        if flip:
            x = self._math("SUBTRACT", 1.0, x)
        z = self._math("DIVIDE", self._math("SUBTRACT", tc[2], center[1] - size[1] / 2), size[1])
        img = self._img(fname)
        self.nt.links.new(self._vec(x, z), img.inputs[0])
        # restrict to one side: y sign
        sidemask = self._math("GREATER_THAN" if side > 0 else "LESS_THAN", tc[1], 0.0)
        a = self._math("MULTIPLY", img.outputs["Alpha"], sidemask)
        self._over(img, alpha=a)

    def _over(self, img, alpha=None):
        mix = self.nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        self.nt.links.new(alpha if alpha is not None else img.outputs["Alpha"], mix.inputs["Factor"])
        self.nt.links.new(self.color_out, mix.inputs[6])
        self.nt.links.new(img.outputs["Color"], mix.inputs[7])
        self.color_out = mix.outputs[2]
        a = alpha if alpha is not None else img.outputs["Alpha"]
        self.thread_mask = a if self.thread_mask is None else self._math("MAXIMUM", self.thread_mask, a)
        # thread relief from image luminance
        bw = self.nt.nodes.new("ShaderNodeRGBToBW")
        self.nt.links.new(img.outputs["Color"], bw.inputs[0])
        h = self._math("MULTIPLY", bw.outputs[0], a)
        b2 = self.nt.nodes.new("ShaderNodeBump")
        b2.inputs["Strength"].default_value = 0.35
        b2.inputs["Distance"].default_value = 0.0008
        self.nt.links.new(h, b2.inputs["Height"])
        self.nt.links.new(self.bump.outputs["Normal"], b2.inputs["Normal"])
        self.nt.links.new(b2.outputs["Normal"], self.bsdf.inputs["Normal"])
        self.bump = b2

    def finish(self):
        self.nt.links.new(self.color_out, self.bsdf.inputs["Base Color"])
        if self.thread_mask is not None:
            # threads: a little glossier, no velvet sheen
            r = self._math("SUBTRACT", self.bsdf.inputs["Roughness"].default_value, self._math("MULTIPLY", self.thread_mask, 0.35))
            self.nt.links.new(r, self.bsdf.inputs["Roughness"])
            if self.kind == "velvet":
                s = self._math("SUBTRACT", 1.0, self.thread_mask)
                self.nt.links.new(s, self.bsdf.inputs["Sheen Weight"])
        return self.m


def tri(name, center, along, down, w, h, t, mat):
    """Flat triangular tab: base centred at `center`, base along `along`, tip towards `down`."""
    along, down = along.normalized(), down.normalized()
    n = along.cross(down).normalized()
    a = center - along * (w / 2); b = center + along * (w / 2); c = center + down * h
    vs = [a, b, c, a + n * t, b + n * t, c + n * t]
    fs = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


# ------------------------------------------------------------------ mesh helpers
def grid_mesh(name, P, wrap_u=True, uv_cyl=None):
    """P: array (nv, nu, 3). Builds quads; optional cylindrical UV ('cyl')."""
    nv, nu, _ = P.shape
    me = bpy.data.meshes.new(name)
    verts = [tuple(p) for row in P for p in row]
    faces = []
    U = nu if wrap_u else nu - 1
    for j in range(nv - 1):
        for i in range(U):
            i2 = (i + 1) % nu
            faces.append((j * nu + i, j * nu + i2, (j + 1) * nu + i2, (j + 1) * nu + i))
    me.from_pydata(verts, [], faces)
    me.update()
    if uv_cyl is not None:
        uvl = me.uv_layers.new(name="cyl")
        for f, poly in zip(faces, me.polygons):
            for k, li in enumerate(poly.loop_indices):
                vi = f[k]
                j, i = divmod(vi, nu)
                u = i / nu
                # seam fix: for the wrapping quad use u=1
                if wrap_u and k in (1, 2) and (f[0] % nu) == nu - 1:
                    u = 1.0
                uvl.data[li].uv = (u, uv_cyl[j])
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    return ob


def solidify(ob, t=0.003, off=1.0):
    s = ob.modifiers.new("solid", "SOLIDIFY")
    s.thickness = t
    s.offset = off
    s.use_even_offset = True
    return s


class BodyProbe:
    def __init__(self, body):
        dg = bpy.context.evaluated_depsgraph_get()
        self.bvh = BVHTree.FromObject(body, dg)

    def ray(self, origin, d, maxd=1.0):
        loc, nrm, idx, dist = self.bvh.ray_cast(Vector(origin), Vector(d).normalized(), maxd)
        return loc, nrm

    def shell_point(self, c, d, off):
        loc, n = self.ray(c, d)
        if loc is None:
            return None
        return loc + Vector(d).normalized() * off


# ------------------------------------------------------------------ skirts
def skirt_surface(kind, L, rw=0.098, n_u=192, n_v=48, flare=1.0, seed=0, twirl=False, z_top=None):
    """Parametric skirt. kind: circle | gathered | gored. Returns P (nv,nu,3), v-coords."""
    rng = np.random.default_rng(seed)
    zt = Z["waist"] if z_top is None else z_top
    th = np.linspace(0, 2 * np.pi, n_u, endpoint=False)
    t = np.linspace(0, 1, n_v)
    P = np.zeros((n_v, n_u, 3))
    ph = rng.uniform(0, 2 * np.pi, 6)
    for j, tv in enumerate(t):
        if kind == "circle":
            n = 9
            mean = rw + (0.30 if twirl else 0.135) * flare * tv ** 0.85
            amp = (0.075 if twirl else 0.055) * flare * tv ** 1.1
            r = mean + amp * (np.sin(n * th + ph[0]) * 0.75 + 0.25 * np.sin(2 * n * th + ph[1]))
            drop = 0.0 if not twirl else -0.10 * tv ** 1.5
            z = zt - tv * L * (0.97 if not twirl else 0.86)
        elif kind == "gathered":
            n = 26
            bell = 1 - np.exp(-tv * 9)
            mean = rw + 0.045 * bell + 0.06 * flare * tv
            amp = 0.010 + 0.016 * tv
            r = mean + amp * np.sin(n * th + ph[0] + 0.4 * np.sin(3 * th + ph[2]))
            z = zt - tv * L
        elif kind == "gored":
            n = 6
            mean = rw + 0.11 * flare * tv ** 0.9
            amp = 0.022 * tv ** 1.4
            r = mean + amp * np.sin(n * th + ph[0]) + 0.006 * tv * np.sin(17 * th + ph[3])
            z = zt - tv * L
        else:
            raise ValueError(kind)
        # front of body is -y; keep a touch more volume at the back (seat)
        r = r * (1 + 0.03 * np.sin(th) * (1 - tv))
        P[j, :, 0] = r * np.cos(th)
        P[j, :, 1] = r * np.sin(th)
        P[j, :, 2] = z
    return P, t


def ruffle_surface(z_top, r_top, depth, n_u=384, n_v=14, folds=60, flare=0.06, seed=1, wave=0.012):
    rng = np.random.default_rng(seed)
    th = np.linspace(0, 2 * np.pi, n_u, endpoint=False)
    t = np.linspace(0, 1, n_v)
    P = np.zeros((n_v, n_u, 3))
    ph = rng.uniform(0, 6.28)
    for j, tv in enumerate(t):
        r = r_top + flare * tv + (0.004 + wave * tv) * np.sin(folds * th + ph)
        P[j, :, 0] = r * np.cos(th)
        P[j, :, 1] = r * np.sin(th)
        P[j, :, 2] = z_top - depth * tv
    return P, t


# ------------------------------------------------------------------ tops
def torso_shell(probe, name, off, keep, n_az=160, n_el=90, el_range=(-75, 78), center=(0, 0, 0.74)):
    """Shell offset from the body along rays from `center`; `keep(p)` decides each face."""
    c = Vector(center)
    az = np.linspace(0, 2 * np.pi, n_az, endpoint=False)
    el = np.radians(np.linspace(el_range[0], el_range[1], n_el))
    P = np.zeros((n_el, n_az, 3))
    ok = np.ones((n_el, n_az), bool)
    for j, e in enumerate(el):
        for i, a in enumerate(az):
            d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
            p = probe.shell_point(c, d, off)
            if p is None:
                ok[j, i] = False
                P[j, i] = c + d * 0.1
            else:
                P[j, i] = p
    ob = grid_mesh(name, P)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    kill = []
    for f in bm.faces:
        cen = f.calc_center_median()
        if not keep(cen):
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    # remove loose verts
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(ob.data); bm.free()
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def keep_gorset(scoop_front=0.775, scoop_back=0.84, strap=(0.045, 0.088), arm_z=0.735, z_bottom=None):
    zb = Z["waist"] - 0.03 if z_bottom is None else z_bottom
    def keep(p):
        x, y, z = abs(p.x), p.y, p.z
        if z < zb:
            return False
        if x > 0.135:
            return False
        if z > (scoop_front if y < 0 else scoop_back) and x < strap[0] + 0.012 * max(0, (z - 0.8) / 0.05):
            # neckline: rounded scoop
            nx = x / strap[0]
            lim = (scoop_front if y < 0 else scoop_back) + 0.06 * nx ** 2.2
            if z > lim:
                return False
        if x > strap[1] - 0.006 and z > arm_z + 0.25 * max(0.0, 0.125 - x):
            return False
        if z > Z["shoulder"] + 0.02:
            return False
        return True
    return keep


def keep_blouse(z_bottom=0.60, neck_f=0.845, neck_b=0.875):
    def keep(p):
        x, y, z = abs(p.x), p.y, p.z
        if z < z_bottom:
            return False
        if x > 0.128 and z > 0.70:
            return False     # sleeve covers the shoulder joint
        if x > 0.15:
            return False
        lim = (neck_f if y < 0 else neck_b) + 0.05 * (x / 0.05) ** 2
        if x < 0.06 and z > lim:
            return False
        if z > 0.905:
            return False
        return True
    return keep


def puff_sleeve(sx, length_t=0.45, puff=0.03, folds=14, band_col=None, arm_abduct_deg=ARM_ABDUCT, n_u=72, n_v=30):
    sh, el, wr, _ = arm_axis(sx, arm_abduct_deg)
    # axis polyline
    def axis_pt(t):
        if t <= 1.0:
            return sh.lerp(el, t)
        return el.lerp(wr, t - 1.0)
    P = np.zeros((n_v, n_u, 3))
    th = np.linspace(0, 2 * np.pi, n_u, endpoint=False)
    ts = np.linspace(-0.12, length_t, n_v)
    for j, t in enumerate(ts):
        c = axis_pt(max(t, 0.0)) + (sh - el).normalized() * (-min(t, 0.0) * 0.185)
        d = (el - sh).normalized() if t < 1 else (wr - el).normalized()
        # frame
        up = Vector((0, 1, 0))
        e1 = d.cross(up).normalized()
        e2 = d.cross(e1).normalized()
        base_r = 0.040 if t < 1 else 0.034
        tt = (t + 0.12) / (length_t + 0.12)
        prof = math.sin(math.pi * min(tt * 1.08, 1.0)) ** 0.7
        if tt > 0.9:
            prof *= max(0.0, 1 - (tt - 0.9) / 0.1) * 0.6
        r = base_r + 0.012 + puff * prof
        for i, a_ in enumerate(th):
            rr = r + (0.0035 + puff * 0.18 * prof) * math.sin(folds * a_)
            p = c + (e1 * math.cos(a_) + e2 * math.sin(a_)) * rr
            P[j, i] = p
    ob = grid_mesh(f"sleeve_{sx}", P)
    return ob, (sh, el, wr, axis_pt(length_t))


def band_ring(center, direction, r, width, name, mat):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=width, location=center, vertices=48)
    ob = bpy.context.active_object
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(direction)
    ob.name = name
    ob.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return ob


def huipil_shell(W=0.35, L=0.275, depth=0.105, n_u=160, n_v=40):
    """Boxy rectangular huipil: superellipse rings hanging from a sloped shoulder top."""
    a, b = W / 2, depth
    z_sh = Z["shoulder"] + 0.012
    th = np.linspace(0, 2 * np.pi, n_u, endpoint=False)
    P = np.zeros((n_v, n_u, 3))
    for j, tv in enumerate(np.linspace(0, 1, n_v)):
        z = z_sh - tv * L
        ex = 3.2
        cx = np.cos(th); sy = np.sin(th)
        x = a * np.sign(cx) * np.abs(cx) ** (2 / ex)
        y = b * np.sign(sy) * np.abs(sy) ** (2 / ex)
        # drape: sides hang slightly in below the arm, hem flares a little
        x = x * (1 - 0.06 * tv * (1 - tv) * 4) * (1 + 0.04 * tv)
        # drop-shoulder: lower the sides at the top
        zz = z - 0.05 * (np.abs(x) / a) ** 2 * (1 - tv) ** 3
        P[j, :, 0] = x; P[j, :, 1] = y; P[j, :, 2] = zz
    side = grid_mesh("huipil_side", P, uv_cyl=np.linspace(0, 1, n_v))
    # top (shoulder yoke) with a square neck opening
    nx, nyf, nyb = 0.075, -0.065, 0.025
    G = 40
    Q = np.zeros((G, n_u, 3))
    for j, s in enumerate(np.linspace(0, 1, G)):
        r_out = P[0]
        # inner = square neck boundary mapped by angle
        cx, sy = np.cos(th), np.sin(th)
        kx = nx / np.maximum(np.abs(cx), 1e-6)
        ky = np.where(sy < 0, -nyf, nyb) / np.maximum(np.abs(sy), 1e-6)
        k = np.minimum(kx, ky)
        inner = np.stack([cx * k, sy * k, np.full(n_u, Z["shoulder"] + 0.03)], 1)
        inner[:, 1] += np.where(sy < 0, 0, 0)
        pt = inner * (1 - s) + r_out * s
        pt[:, 2] = (Z["shoulder"] + 0.032) * (1 - s) + r_out[:, 2] * s + 0.006 * math.sin(math.pi * s)
        Q[j] = pt
    top = grid_mesh("huipil_top", Q)
    return side, top


# ------------------------------------------------------------------ headpiece
def wianek(flowers, ribbons, tex_dir, z=Z["head"] + 0.03, r=0.095):
    objs = []
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.009, location=(0, 0.01, z))
    band = bpy.context.active_object
    band.rotation_euler = (math.radians(-12), 0, 0)
    band.data.materials.append(principled("wreath_band", srgb("#2f5d2a"), rough=0.8))
    objs.append(band)
    n = len(flowers)
    for k, fname in enumerate(flowers * 2):
        ang = math.radians(-90 + (k - n + 0.5) * (150 / (2 * n)))
        x, y = r * math.cos(ang) * 1.02, r * math.sin(ang) * 1.02 + 0.01
        zz = z + 0.01 - (y + r) * math.tan(math.radians(12)) * 0.5 + 0.012
        bpy.ops.mesh.primitive_plane_add(size=0.05, location=(x, y - 0.004, zz))
        p = bpy.context.active_object
        p.rotation_euler = (math.radians(70), 0, ang + math.pi / 2)
        m = bpy.data.materials.new("fl_" + fname)
        m.use_nodes = True
        nt = m.node_tree
        im = nt.nodes.new("ShaderNodeTexImage")
        im.image = bpy.data.images.load(os.path.join(tex_dir, fname), check_existing=True)
        bs = nt.nodes["Principled BSDF"]
        nt.links.new(im.outputs["Color"], bs.inputs["Base Color"])
        nt.links.new(im.outputs["Alpha"], bs.inputs["Alpha"])
        bs.inputs["Roughness"].default_value = 0.7
        bs.inputs["Sheen Weight"].default_value = 0.4
        m.blend_method = "HASHED" if hasattr(m, "blend_method") else None
        p.data.materials.append(m)
        objs.append(p)
    # ribbons: strips hanging from the back, gently waving
    for k, col in enumerate(ribbons):
        off = (k - (len(ribbons) - 1) / 2) * 0.016
        pts = []
        for s in np.linspace(0, 1, 40):
            pts.append((off + 0.012 * math.sin(6 * s + k), 0.10 + 0.03 * s + 0.01 * math.sin(9 * s + k * 1.7), z - 0.01 - s * 0.33))
        cu = bpy.data.curves.new(f"rib{k}", "CURVE")
        cu.dimensions = "3D"
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (*p, 1)
        cu.extrude = 0.0075
        cu.bevel_depth = 0.0
        ob = bpy.data.objects.new(f"ribbon{k}", cu)
        bpy.context.collection.objects.link(ob)
        ob.rotation_euler = (0, 0, 0)
        ob.data.materials.append(principled(f"rib{k}", srgb(col), rough=0.45, sheen=0.5))
        objs.append(ob)
    return objs


# ------------------------------------------------------------------ design dressing
def dress(did, body, twirl=False, for_print=False):
    tex = os.path.join(ROOT, "designs", SLUG[did], "renders", "tex")
    meta = json.load(open(os.path.join(tex, "textures.json")))
    probe = BodyProbe(body)
    objs = []
    L = 0.449  # skirt length at size 110 (0.68 x outside leg)
    mm = lambda k: [v / 1000 for v in meta[k]["size_mm"]]

    def cyl_obj(P, t, name, mat, thick=0.0025):
        ob = grid_mesh(name, P, uv_cyl=t)
        ob.data.materials.append(mat)
        solidify(ob, thick, 1.0)
        objs.append(ob)
        return ob

    def petticoat_lace(z_hem, r_hem, peek=0.02):
        lace = Fabric("lace", "#fbfaf5", "voile", tex)
        lace.add_cyl("lace.png", 120, 0.0, 1.0, tile=True)
        P, t = ruffle_surface(z_hem + 0.01, r_hem - 0.012, 0.01 + peek, folds=70, flare=0.012, wave=0.006)
        cyl_obj(P, t, "petticoat_lace", lace.finish(), 0.0015)

    def blouse_obj(color="#f2ead8", sleeve="short", neck_band=None, collar=None, kind="cotton"):
        fb = Fabric("blouse", color, kind, tex)
        if neck_band:
            w, h = mm(neck_band)
            fb.add_plane(neck_band + ".png", (0.0, 0.832), (w * 2.2, h * 1.0), side=-1)
        m = fb.finish()
        sh = torso_shell(probe, "blouse", 0.006, keep_blouse())
        sh.data.materials.append(m); solidify(sh, 0.002, 1.0); objs.append(sh)
        for sx in (-1, 1):
            if sleeve == "short":
                ob, ax = puff_sleeve(sx, 0.5, 0.026, 14)
            else:
                ob, ax = puff_sleeve(sx, 1.55, 0.022, 16)
            ob.data.materials.append(m); solidify(ob, 0.002, 1.0); objs.append(ob)
            d = (ax[2] - ax[1]).normalized() if sleeve != "short" else (ax[1] - ax[0]).normalized()
            band_mat = m
            if neck_band:
                bf = Fabric("band", color, kind, tex)
                bf.add_cyl(neck_band + ".png", 3, 0.0, 1.0)
                band_mat = bf.finish()
            r = 0.042 if sleeve == "short" else 0.036
            b = band_ring(ax[3], d, r + 0.004, 0.02, f"band_{sx}", m)
            objs.append(b)
            # lace frill under the band
            lb = band_ring(ax[3] + d * 0.016, d, r + 0.012, 0.018, f"frill_{sx}", principled("frill", srgb("#fbfaf5"), 0.7))
            objs.append(lb)
        if collar:
            cm = Fabric("collar", "#fbfaf5", "voile", tex)
            cm.add_cyl(collar + ".png", 6, 0.0, 1.0)
            Pc = np.zeros((10, 120, 3)); tcv = np.linspace(0, 1, 10)
            for j, s in enumerate(tcv):
                for i, a in enumerate(np.linspace(0, 2 * np.pi, 120, endpoint=False)):
                    rr = 0.056 + 0.05 * s
                    x, y = rr * math.cos(a) * 1.05, rr * math.sin(a) * 0.95 + 0.012
                    z = 0.892 - 0.026 * s - (0.035 * (1 - s) if math.sin(a) < 0 else 0) * max(0, -math.sin(a)) ** 2
                    Pc[j, i] = (x, y, z)
            col = grid_mesh("collar", Pc, uv_cyl=tcv)
            # open at centre front
            bm = bmesh.new(); bm.from_mesh(col.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) < 0.006 and f.calc_center_median().y < 0], context="FACES")
            bm.to_mesh(col.data); bm.free()
            col.data.materials.append(cm.finish()); solidify(col, 0.0015, 1.0); objs.append(col)

    def gorset_obj(color, spray=None, tabs=False, trim=None, buttons=None, binding="#c8186f"):
        fg = Fabric("gorset", color, "velvet", tex)
        if spray:
            w, h = mm(spray)
            for sx in (-1, 1):
                fg.add_plane(spray + ".png", (sx * 0.042, 0.735), (w, h), side=-1, flip=(sx > 0))
        m = fg.finish()
        g = torso_shell(probe, "gorset", 0.011, keep_gorset())
        g.data.materials.append(m); solidify(g, 0.0035, 1.0); objs.append(g)
        # front opening gap at CF
        bm = bmesh.new(); bm.from_mesh(g.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) < 0.004 and f.calc_center_median().y < 0], context="FACES")
        bm.to_mesh(g.data); bm.free()
        if trim:
            tm = principled("trim", srgb(trim), 0.6, sheen=0.3)
            for sx in (-1, 1):
                for k in range(12):
                    z = 0.662 + k * 0.0105
                    loc, n = probe.ray((sx * 0.016, 0, z), (0, -1, 0))
                    if loc is None:
                        continue
                    objs.append(tri("tooth", loc + Vector((0, -0.0155, 0)), Vector((0, 0, 1)), Vector((sx, 0, 0)), 0.0105, 0.009, 0.0015, tm))
        if buttons:
            for k in range(6):
                z = 0.672 + k * 0.016
                for sx in (-1, 1):
                    loc, n = probe.ray((sx * 0.007, 0, z), (0, -1, 0))
                    if loc is None:
                        continue
                    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0045, location=loc + Vector((0, -0.016, 0)), segments=16, ring_count=8)
                    b = bpy.context.active_object
                    b.scale = (1, 0.6, 1)
                    b.data.materials.append(principled("button", srgb(buttons[k % 2]), 0.4, sheen=0.6))
                    objs.append(b)
            # stitched-down lacing (zigzag cord)
            pts = []
            for k in range(13):
                z = 0.665 + k * 0.008
                sx = -1 if k % 2 == 0 else 1
                loc, n = probe.ray((sx * 0.007, 0, z), (0, -1, 0))
                if loc is not None:
                    pts.append(loc + Vector((0, -0.017, 0)))
            cu = bpy.data.curves.new("lace_cord", "CURVE"); cu.dimensions = "3D"
            sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
            for i, p in enumerate(pts):
                sp.points[i].co = (*p, 1)
            cu.bevel_depth = 0.0012
            co = bpy.data.objects.new("lace_cord", cu); bpy.context.collection.objects.link(co)
            co.data.materials.append(principled("cord", srgb(binding), 0.5)); objs.append(co)
        if tabs:
            n = 30
            bm_ = principled("binding", srgb(binding), 0.6)
            for i in range(n):
                a = 2 * math.pi * (i + 0.5) / n
                d = Vector((math.cos(a), math.sin(a), 0))
                loc, nn = probe.ray((0, 0, Z["waist"] - 0.01), d)
                if loc is None:
                    continue
                p = loc + d * 0.024
                along = Vector((-math.sin(a), math.cos(a), 0))
                down = Vector((0, 0, -1)) + d * 0.45
                objs.append(tri("tab_bind", p + d * 0.0005, along, down, 0.026, 0.028, 0.0035, bm_))
                objs.append(tri("tab", p + d * 0.0025 + Vector((0, 0, -0.002)), along, down, 0.021, 0.022, 0.0025, m))
        return g

    def waist_band(color, kind="cotton", z=Z["waist"], h=0.03, r=0.099):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(0, 0.004, z), vertices=96)
        ob = bpy.context.active_object
        ob.scale = (1.0, 0.86, 1.0)
        bpy.ops.object.shade_smooth()
        ob.data.materials.append(principled("waistband", srgb(color), 0.8 if kind != "velvet" else 0.9, sheen=1.0 if kind == "velvet" else 0.2))
        objs.append(ob)
        return ob

    # -------------------------------------------------------------- per design
    if did == "D1":
        blouse_obj("#f2ead8", "short", neck_band="poblana_band")
        sk = Fabric("skirt", "#a4161a", "linen", tex)
        # lower 45 % emerald: draw as an opaque band via a 1-px image? use colour mix by v
        uvs = sk._sep(sk._uv("cyl").outputs[0])
        step = sk._math("GREATER_THAN", uvs[1], 0.55)
        mix = sk.nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        sk.nt.links.new(step, mix.inputs["Factor"])
        sk.nt.links.new(sk.color_out, mix.inputs[6])
        mix.inputs[7].default_value = srgb("#1e7b4a")
        sk.color_out = mix.outputs[2]
        # ivory band at the join (behind the garland)
        bandv = (0.55 - 0.056, 0.55 + 0.056)
        inb = sk._math("MULTIPLY", sk._math("GREATER_THAN", uvs[1], bandv[0]), sk._math("LESS_THAN", uvs[1], bandv[1]))
        mix2 = sk.nt.nodes.new("ShaderNodeMix"); mix2.data_type = "RGBA"
        sk.nt.links.new(inb, mix2.inputs["Factor"]); sk.nt.links.new(sk.color_out, mix2.inputs[6])
        mix2.inputs[7].default_value = srgb("#f2ead8")
        sk.color_out = mix2.outputs[2]
        sk.add_cyl("skirt_band.png", 16, 0.55 - 0.05, 0.55 + 0.05)
        P, t = skirt_surface("circle", L, twirl=twirl)
        cyl_obj(P, t, "skirt", sk.finish())
        petticoat_lace(P[-1, :, 2].mean(), np.hypot(P[-1, :, 0], P[-1, :, 1]).mean() * 0.92)
        waist_band("#a4161a", "linen", r=0.1)
        # rebozo sash: torus + bow tails at the back
        bpy.ops.mesh.primitive_torus_add(major_radius=0.104, minor_radius=0.014, location=(0, 0.004, Z["waist"] - 0.005))
        s = bpy.context.active_object; s.scale = (1.0, 0.87, 0.7)
        stripes = principled("rebozo", srgb("#6fa8dc"), 0.8, sheen=0.3); s.data.materials.append(stripes); objs.append(s)
        for sx in (-1, 1):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 0.03, 0.105, Z["waist"] - 0.12))
            tail = bpy.context.active_object; tail.scale = (0.045, 0.004, 0.20); tail.rotation_euler = (0.08, sx * 0.25, 0)
            tail.data.materials.append(stripes); objs.append(tail)
        objs += wianek(["flower_ceibo.png", "flower_dahlia.png"], ["#6fa8dc", "#f2ead8"], tex) if not for_print else []
    elif did == "D2":
        blouse_obj("#f2ead8", "34", kind="linen")
        sk = Fabric("skirt", "#1e7b4a", "wool", tex)
        sk.add_cyl("stripes.png", 21, 0.0, 1.0, tile=True)
        sk.add_cyl("guarda.png", 36, 0.80, 0.80 + 0.050 / L)
        P, t = skirt_surface("gathered", L, twirl=twirl)
        cyl_obj(P, t, "skirt", sk.finish(), 0.003)
        petticoat_lace(P[-1, :, 2].mean(), np.hypot(P[-1, :, 0], P[-1, :, 1]).mean())
        gorset_obj("#161616", spray="gorset_spray")
        waist_band("#161616", "velvet", z=Z["waist"] - 0.012, h=0.03, r=0.104)
        objs += wianek(["flower_poppy.png", "flower_cornflower.png", "flower_ceibo.png", "flower_lowicz_rose.png"],
                       ["#6fa8dc", "#f2ead8", "#1e7b4a", "#e3701f"], tex) if not for_print else []
    elif did == "D3":
        hu = Fabric("huipil", "#5a1022", "velvet", tex)
        w, h = mm("huipil_field")
        hu.add_plane("huipil_field.png", (0.0, 0.705), (w * 1.05, h * 1.05), side=-1)
        hu.add_plane("huipil_field.png", (0.0, 0.705), (w * 1.05, h * 1.05), side=1)
        hm = hu.finish()
        side, top = huipil_shell()
        for o in (side, top):
            o.data.materials.append(hm); solidify(o, 0.004, 1.0); objs.append(o)
        # sawtooth trim at the hem
        for i in range(70):
            a = 2 * math.pi * i / 70
            cx, sy = math.cos(a), math.sin(a)
            x = 0.175 * np.sign(cx) * abs(cx) ** (2 / 3.2) * 1.04
            y = 0.105 * np.sign(sy) * abs(sy) ** (2 / 3.2) * 1.04
            bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.008, depth=0.002, location=(x, y, Z["shoulder"] + 0.012 - 0.275 - 0.004))
            c = bpy.context.active_object
            c.rotation_euler = (math.radians(90), 0, a + math.pi / 2)
            c.data.materials.append(principled("trim", srgb("#1e7b4a"), 0.6, sheen=0.3)); objs.append(c)
        sk = Fabric("enagua", "#5a1022", "velvet", tex)
        hol = 0.3 * L
        Ls = L - hol
        sk.add_cyl("skirt_band.png", 9, 0.70, 0.70 + 0.047 / Ls)
        P, t = skirt_surface("gored", Ls + 0.01, rw=0.10, twirl=twirl)
        cyl_obj(P, t, "enagua", sk.finish(), 0.003)
        zt = P[-1, :, 2].mean() + 0.012
        rt = np.hypot(P[-1, :, 0], P[-1, :, 1]).mean() - 0.004
        ho = Fabric("holan", "#f8f6f0", "cotton", tex)
        ho.add_cyl("holan_edge.png", 58, 0.80, 1.0)
        Pr, tr = ruffle_surface(zt, rt, hol + 0.01, folds=44, flare=0.09 if not twirl else 0.2, wave=0.022)
        cyl_obj(Pr, tr, "holan", ho.finish(), 0.002)
        objs += wianek(["flower_tehuana_rose.png", "flower_poppy.png", "flower_cornflower.png"],
                       ["#c8186f", "#f2961e", "#1e7b4a", "#6fa8dc", "#a4161a"], tex) if not for_print else []
    elif did == "D4":
        blouse_obj("#f2ead8", "short", collar="randa")
        sk = Fabric("skirt", "#e9a23b", "linen", tex)
        sk.add_cyl("flags.png", 4, 0.70, 0.70 + 0.114 / L * 0.9)
        P, t = skirt_surface("circle", L, twirl=twirl)
        cyl_obj(P, t, "skirt", sk.finish())
        petticoat_lace(P[-1, :, 2].mean(), np.hypot(P[-1, :, 0], P[-1, :, 1]).mean() * 0.92)
        gorset_obj("#22408f", spray="gorset_spray", tabs=True, trim="#13706e", buttons=("#c8186f", "#13706e"))
        objs += wianek(["flower_poppy.png", "flower_cornflower.png", "flower_dahlia.png", "flower_cempasuchil.png", "flower_ceibo.png"],
                       ["#f2ead8", "#a4161a", "#1e7b4a", "#f2ead8", "#a4161a", "#6fa8dc"], tex) if not for_print else []
    return objs


# ------------------------------------------------------------------ studio, cameras, render
def studio(sc, samples=64, res=(1000, 1400), wall_y=2.0):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = int(os.environ.get("RES_PCT", "100"))
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.35
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    bg.inputs[0].default_value = (0.82, 0.80, 0.78, 1)
    bg.inputs[1].default_value = 0.18
    # camera sees a light studio grey; lighting stays dim (light-path trick)
    bg2 = nt.nodes.new("ShaderNodeBackground"); bg2.inputs[0].default_value = (0.62, 0.60, 0.57, 1); bg2.inputs[1].default_value = 1.0
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(bg2.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["World Output"].inputs[0])
    # cyclorama floor
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
    fl = bpy.context.active_object
    fl.data.materials.append(principled("floor", (0.36, 0.35, 0.33, 1), 0.9))
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, wall_y, 2.0))
    wall = bpy.context.active_object; wall.rotation_euler = (math.radians(90), 0, 0)
    wall.data.materials.append(principled("wall", (0.16, 0.155, 0.15, 1), 0.95))
    def area(name, loc, rot, energy, size):
        L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.size = size
        o = bpy.data.objects.new(name, L); o.location = loc; o.rotation_euler = rot
        bpy.context.collection.objects.link(o)
    area("key", (-1.4, -1.8, 2.0), (math.radians(55), 0, math.radians(-38)), 230, 1.2)
    area("fill", (1.8, -1.4, 1.2), (math.radians(70), 0, math.radians(52)), 70, 2.0)
    area("rim", (0.6, 1.6, 1.9), (math.radians(-60), 0, math.radians(160)), 180, 1.0)
    area("top", (0, 0, 2.8), (0, 0, 0), 50, 1.5)


VIEWS = {
    "front": ((0, -3.1, 0.62), (0, 0, 0.58)),
    "side": ((3.1, 0, 0.62), (0, 0, 0.58)),
    "back": ((0, 3.1, 0.62), (0, 0, 0.58)),
    "top": ((0.0, -0.35, 3.2), (0, 0, 0.6)),
    "threequarter": ((-2.2, -2.3, 0.85), (0, 0, 0.57)),
    "twirl": ((-2.0, -2.5, 0.75), (0, 0, 0.55)),
}


def camera(view, sc):
    loc, tgt = VIEWS[view]
    cam = bpy.data.cameras.new("cam")
    cam.lens = 85 if view != "top" else 70
    o = bpy.data.objects.new("cam", cam)
    bpy.context.collection.objects.link(o)
    o.location = loc
    d = Vector(tgt) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = o
    return o


def render_views(did, views, samples):
    out = os.path.join(ROOT, "designs", SLUG[did], "renders", "blender")  # keeps the booklet illustrations in renders/
    os.makedirs(out, exist_ok=True)
    for v in views:
        sc = reset()
        body = mannequin()
        dress(did, body, twirl=(v == "twirl"))
        studio(sc, samples, wall_y=(-2.0 if v == "back" else 2.0))
        if v == "back":
            # mirror the light rig so the back is lit like the front
            for o in bpy.data.objects:
                if o.type == "LIGHT":
                    o.location.y *= -1
                    o.rotation_euler.z = math.pi - o.rotation_euler.z
                    o.rotation_euler.x = -o.rotation_euler.x if o.name in ("rim",) else o.rotation_euler.x
        if v == "twirl":
            # skirt turns: rotate whole figure a little for a 'mid-spin' look
            pass
        camera(v, sc)
        sc.render.filepath = os.path.join(out, f"{did}_{v}.png")
        bpy.ops.render.render(write_still=True)
        print("wrote", sc.render.filepath, flush=True)


def export_print(did, height_mm=150.0):
    """Join everything into one watertight solid (voxel remesh) and write STL."""
    sc = reset()
    body = mannequin()
    objs = dress(did, body, for_print=True)
    # thicken garments for printing (0.9 mm at 1:7.3 scale ~ 6.5 mm real)
    for o in bpy.data.objects:
        if o.type == "MESH":
            for m in o.modifiers:
                if m.type == "SOLIDIFY":
                    m.thickness = max(m.thickness, 0.0065)
    meshes = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.name not in ("floor", "wall")]
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    ob = bpy.context.active_object
    rm = ob.modifiers.new("remesh", "REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = 0.0035
    bpy.ops.object.modifier_apply(modifier="remesh")
    dec = ob.modifiers.new("dec", "DECIMATE"); dec.ratio = 0.5
    bpy.ops.object.modifier_apply(modifier="dec")
    s = (height_mm / 1000.0) / H
    ob.scale = (s * 1000, s * 1000, s * 1000)   # STL in mm
    bpy.ops.object.transform_apply(scale=True)
    out = os.path.join(ROOT, "designs", SLUG[did], "print")
    os.makedirs(out, exist_ok=True)
    fn = os.path.join(out, f"{did}_figurine_{int(height_mm)}mm.stl")
    bpy.ops.wm.stl_export(filepath=fn, export_selected_objects=True, apply_modifiers=True)
    print("wrote", fn)
    return fn


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("design")
    ap.add_argument("--views", default="front,side,back,top,threequarter,twirl")
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--print-only", action="store_true")
    ap.add_argument("--no-print", action="store_true")
    a = ap.parse_args()
    if not a.print_only:
        render_views(a.design, [v for v in a.views.split(",") if v], a.samples)
    if not a.no_print:
        export_print(a.design)
