
import bpy, bmesh, math, random, os, json, time
from mathutils import Vector, Matrix
TAU = math.tau
CFG = {}; CUR = {"coll": None, "pre": ""}
MASTER = "JAKING_BATTLE_TOPS"
A = ["Drakon","Nova","Quasar","Pulsar","Helix","Zenith","Tempest","Obsidian","Solar","Lunar","Photon","Ion","Plasma","Cryo","Magma","Volt","Titan","Specter","Raptor","Vortex","Aether","Onyx","Comet","Nebula","Eclipse"]
B = ["Zero","Fang","Reaver","Bastion","Halo","Surge","Lancer","Warden","Cyclone","Prime"]
METALS = [("Titanium",(0.62,0.63,0.66)),("Gunmetal",(0.12,0.13,0.15)),("Gold",(1.0,0.72,0.25)),("Copper",(0.9,0.45,0.3)),("BlackChrome",(0.03,0.03,0.035)),
          ("Pearl",(0.85,0.86,0.9)),("Crimson",(0.5,0.02,0.03)),("Cobalt",(0.03,0.1,0.5)),("Emerald",(0.02,0.3,0.12)),("Violet",(0.2,0.05,0.45))]
ENERGY = [("Blue",(0.0,0.5,1.0)),("Red",(1.0,0.07,0.04)),("Green",(0.1,1.0,0.25)),("Purple",(0.55,0.15,1.0)),("Orange",(1.0,0.38,0.02)),
          ("Cyan",(0.0,1.0,0.9)),("Pink",(1.0,0.1,0.55)),("Yellow",(1.0,0.8,0.05)),("White",(0.75,0.88,1.0))]
NBS = {"attack":[4,3,5,3,6,4,5],"defense":[6,8,7,5,6,8,7],"stamina":[3,2,4,5,3,6,2],"balance":[4,6,4,8,6,4,6]}
def variant_cfg(i):
    t = ["attack","defense","stamina","balance"][i % 4]
    name = A[i % 25] + " " + B[(i*3 + i//25) % 10]
    rnd = random.Random(2200 + i)
    base = {"attack":(88,42,35),"defense":(40,90,50),"stamina":(35,50,92),"balance":(65,65,65)}[t]
    return dict(i=i, name=name, type=t, nb=NBS[t][(i//4) % 7], peak=1.02+0.02*((i*5) % 4), curve=1.2+0.3*((i*3) % 3),
        lugs=3+(i*5) % 7, crystals=3+(i*2) % 6, planets=3+(i % 3), bit=["point","flat","ball","gear"][(i*3+i//4) % 4],
        emblem=["dragon","bolt","crown","star","vortex"][i % 5], metal=METALS[(i*3) % 10], energy=ENERGY[(i*4+i//9) % 9],
        pre=f"V{i+1:02d}_", coll=f"V{i+1:02d}_{name.replace(' ','_')}", slug=f"v{i+1:02d}-{name.lower().replace(' ','-')}",
        stats=[min(99, b+rnd.randint(-8, 8)) for b in base], grid=((i % 10)*3.0, -(i//10)*3.0))
def col(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        (bpy.data.collections[parent] if parent else bpy.context.scene.collection).children.link(c)
    return c
def lcol(name): return bpy.context.view_layer.layer_collection.children[MASTER].children[name]
def O(name): return bpy.data.objects[CUR["pre"] + name]
def empty(name, parent=None):
    e = bpy.data.objects.new(CUR["pre"] + name, None); e.empty_display_size = 0.2
    col(CUR["coll"], MASTER).objects.link(e)
    if parent: e.parent = parent
    return e
def new_obj(name, bm, mat=None, parent=None, bevel=0.0, seg=2, sharp=30):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp): e.smooth = False
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(CUR["pre"] + name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(CUR["pre"] + name, me); col(CUR["coll"], MASTER).objects.link(ob)
    if mat: me.materials.append(mat)
    if bevel > 0:
        m = ob.modifiers.new("Bevel", "BEVEL"); m.width = bevel; m.segments = seg
        m.limit_method = 'ANGLE'; m.angle_limit = math.radians(sharp)
        try: m.harden_normals = True
        except Exception: pass
    m = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL"); m.keep_sharp = True
    if parent: ob.parent = parent
    return ob
def sweep(bm, profiles, closed=True):
    rings = [[bm.verts.new((r*math.cos(t), r*math.sin(t), z)) for r, z in pts] for t, pts in profiles]
    n = len(rings); k = len(rings[0])
    for i in (range(n) if closed else range(n-1)):
        a = rings[i]; b = rings[(i+1) % n]
        for j in range(k):
            try: bm.faces.new((a[j], a[(j+1) % k], b[(j+1) % k], b[j]))
            except Exception: pass
    if not closed:
        for ring in (rings[0], rings[-1]):
            if k == 4: bm.faces.new(ring)
            else:
                lo, hi = 0, k-1
                while hi - lo >= 2:
                    if hi - lo == 2: bm.faces.new((ring[lo], ring[lo+1], ring[hi])); break
                    bm.faces.new((ring[lo], ring[lo+1], ring[hi-1], ring[hi])); lo += 1; hi -= 1
    return rings
def lathe(bm, prof, seg=96): return sweep(bm, [(TAU*i/seg, prof) for i in range(seg)], True)
def gear(bm, r_in, r_root, r_tip, teeth, z0, z1, phase=0.0, cx=0.0, cy=0.0):
    profs = []
    for i in range(teeth):
        for f, r in ((0.0, r_root), (0.22, r_root), (0.34, r_tip), (0.66, r_tip), (0.78, r_root)):
            profs.append((phase + TAU*(i+f)/teeth, [(r_in, z0), (r_in, z1), (r, z1), (r, z0)]))
    for ring in sweep(bm, profs, True):
        for v in ring: v.co.x += cx; v.co.y += cy
def box(bm, sx, sy, sz, loc, rotz=0.0, tilt=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(loc) @ Matrix.Rotation(rotz, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Diagonal((sx, sy, sz, 1)))
def cyl(bm, r1, r2, depth, loc, seg=24):
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=depth, matrix=Matrix.Translation(loc))
def R(k, s):
    t = CFG["type"]
    if t in ("attack", "balance"):
        peak = CFG["peak"]
        if t == "balance" and k % 2: peak = 0.86 + (peak-0.86)*0.45
        if s < 0.80: return 0.86 + (peak-0.86)*(s/0.80)**CFG["curve"]
        if s < 0.84: return peak - (s-0.80)/0.04*(peak-0.81)
        return 0.81 + (s-0.84)/0.16*0.05
    if t == "defense":
        if s < 0.88: return 0.97 + 0.04*math.sin(math.pi*s/0.88)
        if s < 0.90: return 0.97 - (s-0.88)/0.02*0.05
        if s < 0.98: return 0.92
        return 0.92 + (s-0.98)/0.02*0.05
    return 0.95 + 0.06*abs(math.sin(math.pi*s))**0.7
def lift(s):
    if CFG["type"] in ("attack", "balance"): return 0.07*min(s/0.8, 1.0) if s < 0.84 else 0.0
    return 0.04*math.sin(math.pi*s)
def sec(k, s0, s1, n):
    w = TAU/CFG["nb"]
    return [(w*(k + s0 + (s1-s0)*i/n), s0 + (s1-s0)*i/n) for i in range(n+1)]
def all_fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    out = []
    try:
        for layer in ad.action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: out += list(cb.fcurves)
    except Exception: out = list(getattr(ad.action, "fcurves", []))
    return out
def kf(ob, path, vals, linear=True):
    for f, val in vals:
        setattr(ob, path, val); ob.keyframe_insert(path, frame=f)
    if linear:
        for fc in all_fcurves(ob):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# ---------------- materials ----------------
def mk(name, base, metal=0.0, rough=0.5, emit=None, estr=0.0, trans=0.0, ior=1.45, aniso=0.0, coat=0.0, alpha=1.0, pulse=False):
    m = bpy.data.materials.get(name)
    if m: return m, None, None
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None:
        b = nt.nodes.new("ShaderNodeBsdfPrincipled"); out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(b.outputs[0], out.inputs[0])
    def s(k, v):
        if k in b.inputs: b.inputs[k].default_value = v
    s("Base Color", (*base, 1)); s("Metallic", metal); s("Roughness", rough); s("IOR", ior)
    s("Transmission Weight", trans); s("Anisotropic", aniso); s("Coat Weight", coat); s("Alpha", alpha)
    if emit: s("Emission Color", (*emit, 1)); s("Emission Strength", estr)
    m.diffuse_color = (*base, 1); m.metallic = metal; m.roughness = rough
    if pulse:
        inp = b.inputs["Emission Strength"]
        for f in range(1, 242, 30):
            inp.default_value = estr; inp.keyframe_insert("default_value", frame=f)
            if f < 241: inp.default_value = estr*2.4; inp.keyframe_insert("default_value", frame=f+15)
        inp.default_value = estr
    return m, nt, b
def radial_brush(nt, b, scale, r0, r1, bump):
    N = nt.nodes; L = nt.links
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    xy = N.new("ShaderNodeCombineXYZ"); L.new(sep.outputs[0], xy.inputs[0]); L.new(sep.outputs[1], xy.inputs[1])
    ln = N.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; L.new(xy.outputs[0], ln.inputs[0])
    cv = N.new("ShaderNodeCombineXYZ"); L.new(ln.outputs["Value"], cv.inputs[0]); L.new(sep.outputs[2], cv.inputs[1])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 3; L.new(cv.outputs[0], nz.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = r0; mr.inputs["To Max"].default_value = r1
    L.new(nz.outputs[0], mr.inputs["Value"]); L.new(mr.outputs[0], b.inputs["Roughness"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.002
    L.new(nz.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
def mats(v):
    mn, mc = v["metal"]; en, ec = v["energy"]; d = {}
    m, nt, b = mk(f"DZ_{mn}_Brushed", mc, 1.0, 0.3, aniso=0.6)
    if nt: radial_brush(nt, b, 260, 0.2, 0.42, 0.06)
    d["metal"] = m
    m, nt, b = mk("DZ_Aluminum_Machined", (0.30, 0.32, 0.36), 1.0, 0.35, aniso=0.4)
    if nt: radial_brush(nt, b, 420, 0.25, 0.45, 0.04)
    d["alu"] = m
    d["chrome"] = mk("DZ_Chrome", (0.92, 0.94, 0.97), 1.0, 0.05)[0]
    d["gold"] = mk("DZ_Gold_Accent", (1.0, 0.72, 0.18), 1.0, 0.18, emit=(1.0, 0.6, 0.1), estr=0.4)[0]
    d["black"] = mk("DZ_Black_Anodized", (0.02, 0.022, 0.03), 0.8, 0.4)[0]
    m, nt, b = mk("DZ_Carbon_Fiber", (0.03, 0.03, 0.035), 0.2, 0.3, coat=1.0)
    if nt:
        tc = nt.nodes.new("ShaderNodeTexCoord"); ch = nt.nodes.new("ShaderNodeTexChecker"); ch.inputs["Scale"].default_value = 90
        ch.inputs["Color1"].default_value = (0.012, 0.012, 0.015, 1); ch.inputs["Color2"].default_value = (0.07, 0.07, 0.08, 1)
        nt.links.new(tc.outputs["Object"], ch.inputs["Vector"]); nt.links.new(ch.outputs["Color"], b.inputs["Base Color"])
    d["carbon"] = m
    d["eplate"] = mk("DZ_Emblem_Plate", (0.004, 0.006, 0.012), 0.6, 0.2, coat=1.0)[0]
    glass = tuple(0.12 + 0.75*c for c in ec); solid = tuple(0.03 + 0.6*c for c in ec)
    d["sapph"] = mk(f"DZ_Sapphire_{en}", glass, 0.0, 0.03, trans=1.0, ior=1.55, coat=0.5)[0]
    d["solid"] = mk(f"DZ_SapphireSolid_{en}", solid, 0.0, 0.08, trans=0.75, ior=1.5, emit=ec, estr=0.3)[0]
    d["crystal"] = mk(f"DZ_EnergyCrystal_{en}", ec, 0.0, 0.1, emit=ec, estr=3.2, pulse=True)[0]
    d["line"] = mk(f"DZ_EnergyLine_{en}", ec, 0.0, 0.3, emit=ec, estr=2.6, pulse=True)[0]
    d["trail"] = mk(f"DZ_EnergyTrail_{en}", ec, 0.0, 0.3, emit=ec, estr=2.0, alpha=0.3)[0]
    d["emblem"] = mk(f"DZ_Emblem_{en}", ec, 0.3, 0.25, emit=ec, estr=3.0)[0]
    m, nt, b = mk(f"DZ_HoloCircuit_{en}", tuple(c*0.06 for c in ec), 0.5, 0.3, emit=ec, estr=1.0)
    if nt:
        tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 22
        br.inputs["Mortar Size"].default_value = 0.035; br.offset = 0.37
        mu = nt.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 5.0
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Fac"], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs["Emission Strength"])
    d["holo"] = m
    return d
# ---------------- emblems / text ----------------
DRAGON = [(0.95,0.10),(0.70,0.32),(0.25,0.42),(0.05,0.50),(-0.75,0.95),(-0.30,0.38),(-0.95,0.45),(-0.45,0.10),(-0.90,-0.15),(-0.35,-0.25),(-0.55,-0.75),(0.0,-0.55),(0.80,-0.35),
          (0.62,-0.18),(0.50,-0.28),(0.38,-0.14),(0.26,-0.26),(0.14,-0.12),(-0.05,-0.12),(0.10,0.0),(0.22,-0.08),(0.34,0.03),(0.46,-0.06),(0.58,0.05),(0.72,-0.03)]
BOLT = [(0.15,0.95),(-0.55,0.05),(-0.08,0.05),(-0.35,-0.95),(0.55,0.15),(0.08,0.15),(0.45,0.95)]
CROWN = [(-0.8,-0.55),(-0.92,0.5),(-0.45,0.02),(0.0,0.8),(0.45,0.02),(0.92,0.5),(0.8,-0.55)]
def emblem_pts(v):
    e = v["emblem"]
    if e == "dragon": return DRAGON
    if e == "bolt": return BOLT
    if e == "crown": return CROWN
    n = max(v["nb"], 4) if e == "star" else 5; pts = []
    for j in range(n):
        a = TAU*j/n + math.pi/2; st = TAU/n
        pts.append((0.95*math.cos(a), 0.95*math.sin(a)))
        b2 = a + (0.5*st if e == "star" else 0.78*st); rr = 0.4 if e == "star" else 0.32
        pts.append((rr*math.cos(b2), rr*math.sin(b2)))
    return pts
def poly_obj(name, pts2, z0, z1, mat, parent, S=0.165):
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x*S, y*S, z0)) for x, y in pts2])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, z1-z0), verts=[g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return new_obj(name, bm, mat, parent, sharp=20)
def letter(chx):
    nm = "DZ_letter_%d" % ord(chx); me = bpy.data.meshes.get(nm)
    if me: return me
    cu = bpy.data.curves.new("tmp", 'FONT'); cu.body = chx; cu.size = 1.0; cu.align_x = 'CENTER'; cu.extrude = 0.08
    ob = bpy.data.objects.new("tmp", cu); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.name = nm; me.use_fake_user = True
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    return me
def arc_text(name, text, k, mat, parent, r=0.725, z=0.329):
    w = TAU/CFG["nb"]; n = len(text); adv = min(0.041, 0.6*w*r*0.9/n); size = adv*1.27; mid = w*(k+0.40); bm = bmesh.new()
    for i, chx in enumerate(text):
        if chx == " ": continue
        me = letter(chx).copy(); phi = mid + ((n-1)/2 - i)*adv/r; rr = r - size*0.35
        me.transform(Matrix.Translation((rr*math.cos(phi), rr*math.sin(phi), z)) @ Matrix.Rotation(phi - math.pi/2, 4, 'Z') @ Matrix.Scale(size, 4))
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    return new_obj(name, bm, mat, parent, sharp=30)
# ---------------- build ----------------
def build_variant(i):
    v = variant_cfg(i); CFG.clear(); CFG.update(v); CUR["coll"] = v["coll"]; CUR["pre"] = v["pre"]
    col(MASTER); mt = mats(v); nb = v["nb"]; w = TAU/nb; N = 50; t = v["type"]
    top = empty("Top"); top.location = (0, 0, -0.72)
    root = empty("Root", top); root.location = (0, 0, 0.72)
    L1 = empty("Layer1_Blade", root); L2 = empty("Layer2_Ratchet", root); L3 = empty("Layer3_Bit", root); core = empty("Reactor_Core", L1)
    bm = bmesh.new(); profs = []
    for k in range(nb):
        for j in range(N):
            s = j/N; Rr = R(k, s); lf = lift(s)
            profs.append((w*(k+s), [(0.60, 0.0), (0.60, 0.20+lf), (0.60+0.5*(Rr-0.60), 0.24+lf), (Rr-0.06, 0.17), (Rr, 0.09), (Rr-0.04, 0.0)]))
    sweep(bm, profs, True); new_obj("Blade_ArmorRing", bm, mt["metal"], L1, bevel=0.006, seg=3)
    e_rng, c_rng = {"attack": ((0.52, 0.80), (0.06, 0.50)), "balance": ((0.52, 0.80), (0.06, 0.50)), "defense": ((0.30, 0.60), (0.63, 0.87)), "stamina": ((0.35, 0.65), (0.70, 0.97))}[t]
    eg = 0.035 if t in ("attack", "balance") else 0.012
    for k in range(nb):
        bm = bmesh.new()
        sweep(bm, [(th, [(0.63, 0.20), (0.63, 0.325), (R(k, s)-0.17, 0.325), (R(k, s)-0.13, 0.285), (R(k, s)-0.13, 0.20)]) for th, s in sec(k, 0.10, 0.70, 30)], False)
        p = new_obj(f"ArmorPlate_{k+1}", bm, mt["alu"], L1, bevel=0.005, seg=2)
        bm = bmesh.new(); profs = []; n = 14
        for j, (th, s) in enumerate(sec(k, e_rng[0], e_rng[1], n)):
            Rr = R(k, s); g = eg*(j/n)
            profs.append((th, [(Rr-0.075, 0.045), (Rr-0.075, 0.185), (Rr+g, 0.115), (Rr+g, 0.065)]))
        sweep(bm, profs, False); new_obj(f"AttackEdge_{k+1}", bm, mt["chrome"], L1, bevel=0.003, seg=2)
        bm = bmesh.new()
        sweep(bm, [(th, [(R(k, s)-0.043, 0.10), (R(k, s)-0.043, 0.156), (R(k, s)-0.017, 0.123), (R(k, s)-0.017, 0.10)]) for th, s in sec(k, c_rng[0], c_rng[1], 24)], False)
        new_obj(f"EnergyConduit_{k+1}", bm, mt["line"], L1)
        bm = bmesh.new()
        sweep(bm, [(th, [(0.655, 0.32), (0.655, 0.329), (0.668, 0.329), (0.668, 0.32)]) for th, s in sec(k, 0.14, 0.66, 26)], False)
        new_obj(f"PulseChannel_{k+1}", bm, mt["line"], p)
        th = w*(k+0.92); r = 0.76; zz = lift(0.92)
        bm = bmesh.new(); cyl(bm, 0.035, 0.028, 0.05, (r*math.cos(th), r*math.sin(th), 0.235+zz), 8)
        new_obj(f"ShieldEmitter_Housing_{k+1}", bm, mt["chrome"], L1, bevel=0.003)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.02, matrix=Matrix.Translation((r*math.cos(th), r*math.sin(th), 0.275+zz)))
        new_obj(f"ShieldEmitter_Node_{k+1}", bm, mt["crystal"], L1, sharp=5)
        bm = bmesh.new(); nf = 5 if nb <= 5 else 3
        for j in range(nf):
            s = 0.745 + j*0.027*5/nb*min(nb, 5)/5 if nb <= 5 else 0.75 + j*0.035; t2 = w*(k+s)
            box(bm, 0.10, 0.008, 0.05, (0.70*math.cos(t2), 0.70*math.sin(t2), 0.25+lift(s)), t2)
        new_obj(f"VentFins_{k+1}", bm, mt["black"], L1, bevel=0.0015, seg=1)
        bm = bmesh.new()
        for sb in (0.13, 0.67):
            t2 = w*(k+sb); cyl(bm, 0.016, 0.016, 0.012, (0.69*math.cos(t2), 0.69*math.sin(t2), 0.331), 6)
        new_obj(f"HexBolts_{k+1}", bm, mt["chrome"], p, bevel=0.002, seg=1)
    arc_text("Brand_JaKingStudios", "JAKING STUDIOS", 0, mt["chrome"], O("ArmorPlate_1"))
    arc_text("Brand_Name", v["name"].upper(), 1, mt["gold"], O("ArmorPlate_2"))
    if nb >= 4: arc_text("Brand_Champion2200", "CHAMPION 2200", 2, mt["gold"], O("ArmorPlate_3"))
    # reactor
    bm = bmesh.new(); lathe(bm, [(0.0, 0.0), (0.0, 0.03), (0.60, 0.03), (0.60, 0.0)]); new_obj("Reactor_BasePlate", bm, mt["carbon"], L1)
    bm = bmesh.new(); lathe(bm, [(0.20, 0.031), (0.20, 0.036), (0.575, 0.036), (0.575, 0.031)]); new_obj("Reactor_HoloCircuit", bm, mt["holo"], L1)
    bm = bmesh.new(); profs = []; T = 48
    for j in range(T):
        for f, r in ((0.0, 0.47), (0.22, 0.47), (0.34, 0.44), (0.66, 0.44), (0.78, 0.47)):
            profs.append((TAU*(j+f)/T, [(r, 0.04), (r, 0.085), (0.52, 0.085), (0.52, 0.04)]))
    sweep(bm, profs, True); new_obj("Gear_Ring", bm, mt["alu"], L1, bevel=0.002, seg=1)
    bm = bmesh.new(); gear(bm, 0.06, 0.165, 0.195, 18, 0.04, 0.09); new_obj("Gear_Sun", bm, mt["chrome"], core, bevel=0.002, seg=1)
    for j in range(v["planets"]):
        a = TAU*j/v["planets"]; cx, cy = 0.315*math.cos(a), 0.315*math.sin(a)
        bm = bmesh.new(); gear(bm, 0.035, 0.095, 0.122, 12, 0.042, 0.088, a, cx, cy); new_obj(f"Gear_Planet_{j+1}", bm, mt["metal"], core, bevel=0.002, seg=1)
        bm = bmesh.new(); cyl(bm, 0.03, 0.03, 0.07, (cx, cy, 0.07), 12); new_obj(f"Gear_PlanetPin_{j+1}", bm, mt["gold"], core, bevel=0.002, seg=1)
    nc = v["crystals"]
    for j in range(nc):
        a = TAU*(j+0.5)/nc; bm = bmesh.new()
        tp = bm.verts.new((0, 0, 0.085)); bt = bm.verts.new((0, 0, -0.065))
        r1 = [bm.verts.new((0.036*math.cos(TAU*q/6), 0.036*math.sin(TAU*q/6), 0.02)) for q in range(6)]
        r2 = [bm.verts.new((0.03*math.cos(TAU*q/6), 0.03*math.sin(TAU*q/6), -0.04)) for q in range(6)]
        for q in range(6):
            bm.faces.new((r1[q], r1[(q+1) % 6], tp)); bm.faces.new((r2[(q+1) % 6], r2[q], bt)); bm.faces.new((r1[q], r2[q], r2[(q+1) % 6], r1[(q+1) % 6]))
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0.40*math.cos(a), 0.40*math.sin(a), 0.175)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(14), 4, 'Y'), verts=bm.verts)
        new_obj(f"EnergyCrystal_{j+1}", bm, mt["crystal"], core, sharp=5)
    bm = bmesh.new(); rnd = random.Random(v["i"])
    for j in range(18):
        a = rnd.uniform(0, TAU); r = rnd.uniform(0.28, 0.52); z = rnd.uniform(0.12, 0.27)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(0.006, 0.013), matrix=Matrix.Translation((r*math.cos(a), r*math.sin(a), z)))
    new_obj("FloatingEnergyShards", bm, mt["crystal"], core, sharp=5)
    bm = bmesh.new()
    for z in (0.105, 0.135, 0.165, 0.195): lathe(bm, [(0.245, z-0.008), (0.245, z+0.008), (0.262, z+0.008), (0.262, z-0.008)], 48)
    new_obj("Generator_Coils", bm, mt["gold"], L1, bevel=0.002, seg=1)
    bm = bmesh.new(); lathe(bm, [(0.0, 0.09), (0.0, 0.245), (0.215, 0.245), (0.245, 0.225), (0.245, 0.09)], 64); new_obj("Emblem_Hub", bm, mt["chrome"], L1, bevel=0.003)
    bm = bmesh.new(); lathe(bm, [(0.0, 0.245), (0.0, 0.25), (0.205, 0.25), (0.205, 0.245)], 64); new_obj("Emblem_Plate", bm, mt["eplate"], L1)
    bm = bmesh.new(); lathe(bm, [(0.2, 0.25), (0.2, 0.256), (0.212, 0.256), (0.212, 0.25)], 64); new_obj("Emblem_GlowRing", bm, mt["line"], L1)
    poly_obj("Emblem_" + v["emblem"].title(), emblem_pts(v), 0.25, 0.258, mt["emblem"], L1)
    if v["emblem"] == "dragon":
        poly_obj("Emblem_DragonEye", [(0.12, 0.22), (0.44, 0.20), (0.30, 0.33)], 0.258, 0.262, mt["gold"], L1)
        poly_obj("Emblem_DragonHornTip", [(-0.75, 0.95), (-0.42, 0.66), (-0.52, 0.55)], 0.258, 0.262, mt["gold"], L1)
    bm = bmesh.new(); lathe(bm, [(0.585, 0.031), (0.585, 0.24), (0.54, 0.30), (0.42, 0.335), (0.25, 0.35), (0.0, 0.352), (0.0, 0.337), (0.25, 0.335), (0.41, 0.32), (0.525, 0.288), (0.568, 0.235), (0.568, 0.031)])
    new_obj("Reactor_Dome", bm, mt["sapph"], L1, sharp=40)
    # ratchet
    lg = v["lugs"]
    bm = bmesh.new(); lathe(bm, [(0.0, -0.005), (0.56, -0.005), (0.56, -0.16), (0.30, -0.16), (0.0, -0.16)]); new_obj("Ratchet_Disc", bm, mt["carbon"], L2, bevel=0.004)
    bm = bmesh.new(); gear(bm, 0.50, 0.57, 0.665, lg, -0.145, -0.04); new_obj("Ratchet_Lugs", bm, mt["metal"], L2, bevel=0.005, seg=2)
    bm = bmesh.new(); lathe(bm, [(0.67, -0.004), (0.80, -0.004), (0.815, -0.02), (0.80, -0.05), (0.67, -0.05)], 128); new_obj("MagneticCombatRing", bm, mt["chrome"], L2, bevel=0.003)
    bm = bmesh.new(); lathe(bm, [(0.812, -0.012), (0.82, -0.02), (0.812, -0.028), (0.80, -0.02)], 128); new_obj("MagneticRing_Glow", bm, mt["line"], L2)
    bm = bmesh.new()
    for j in range(lg):
        a = TAU*(j+0.89)/lg
        cyl(bm, 0.022, 0.022, 0.10, (0.60*math.cos(a), 0.60*math.sin(a), -0.095), 12); cyl(bm, 0.03, 0.03, 0.02, (0.60*math.cos(a), 0.60*math.sin(a), -0.05), 12)
    new_obj("ShockAbsorbers", bm, mt["chrome"], L2, bevel=0.002, seg=1)
    bm = bmesh.new()
    for j in range(12):
        a = TAU*j/12; box(bm, 0.05, 0.035, 0.014, (0.735*math.cos(a), 0.735*math.sin(a), -0.054), a)
    new_obj("MagneticStabilizers", bm, mt["black"], L2, bevel=0.002, seg=1)
    # bit
    bt = v["bit"]
    bm = bmesh.new(); lathe(bm, [(0.0, -0.16), (0.30, -0.16), (0.30, -0.235), (0.225, -0.30), (0.20, -0.43), (0.125, -0.51), (0.105, -0.60), (0.0, -0.60)], 64)
    new_obj("Bit_Body", bm, mt["solid"], L3, bevel=0.004)
    gr = (0.215, 0.30, 16) if bt == "gear" else (0.215, 0.262, 12)
    bm = bmesh.new(); gear(bm, 0.19, gr[0], gr[1], gr[2], -0.42, -0.325); new_obj("Bit_Gear", bm, mt["alu"], L3, bevel=0.003, seg=1)
    tip = {"point": [(0.0, -0.60), (0.105, -0.60), (0.075, -0.68), (0.03, -0.715), (0.0, -0.72)],
           "gear": [(0.0, -0.60), (0.105, -0.60), (0.075, -0.68), (0.03, -0.715), (0.0, -0.72)],
           "flat": [(0.0, -0.60), (0.105, -0.60), (0.115, -0.70), (0.10, -0.72), (0.0, -0.72)],
           "ball": [(0.0, -0.60), (0.105, -0.60), (0.115, -0.64), (0.10, -0.685), (0.06, -0.712), (0.0, -0.72)]}[bt]
    bm = bmesh.new(); lathe(bm, tip, 48); new_obj("Bit_Tip_" + bt.title(), bm, mt["chrome"], L3, bevel=0.002)
    bm = bmesh.new(); lathe(bm, [(0.298, -0.19), (0.31, -0.19), (0.31, -0.21), (0.298, -0.21)], 64); new_obj("Bit_GlowRing", bm, mt["line"], L3)
    bm = bmesh.new()
    for j in range(3):
        a = TAU*j/3 + 0.3; box(bm, 0.07, 0.03, 0.09, (0.215*math.cos(a), 0.215*math.sin(a), -0.275), a, math.radians(-25))
    new_obj("Bit_TuningModules", bm, mt["gold"], L3, bevel=0.003, seg=1)
    # FX: spin trails, ground shockwaves, spark emitter
    for k in range(nb):
        bm = bmesh.new(); profs = []; n = 28
        for j in range(n+1):
            f = j/n; th = w*(k + 0.2) - f*min(w*0.75, 1.5); wd = 0.004 + 0.05*(1-f)**1.5; r = 1.10 + 0.06*f
            profs.append((th, [(r, 0.12-wd), (r, 0.12+wd), (r+0.006, 0.12+wd), (r+0.006, 0.12-wd)]))
        sweep(bm, profs, False); new_obj(f"FX_EnergyTrail_{k+1}", bm, mt["trail"], root)
    for q in range(2):
        bm = bmesh.new(); lathe(bm, [(0.94, 0.004), (0.94, 0.008), (1.0, 0.008), (1.0, 0.004)], 96)
        sw = new_obj(f"FX_Shockwave_{q+1}", bm, mt["trail"], top)
        keys = []
        for c in range(7):
            f0 = 1 + c*40 + q*20
            keys += [(f0, (0.35, 0.35, 1.0)), (f0+39, (2.6, 2.6, 1.0))]
        kf(sw, "scale", keys)
    bm = bmesh.new(); lathe(bm, [(1.0, 0.08), (1.0, 0.10), (1.02, 0.10), (1.02, 0.08)], 48)
    em = new_obj("FX_SparkEmitter", bm, mt["chrome"], root)
    try:
        proto = bpy.data.objects.get("DZ_SparkProto_" + v["energy"][0])
        if not proto:
            pm = bmesh.new(); bmesh.ops.create_icosphere(pm, subdivisions=1, radius=1.0)
            me = bpy.data.meshes.new("DZ_SparkProto_" + v["energy"][0]); pm.to_mesh(me); pm.free(); me.materials.append(mt["crystal"])
            proto = bpy.data.objects.new("DZ_SparkProto_" + v["energy"][0], me); col("DZ_PROTOS").objects.link(proto); proto.location = (0, 0, -50)
        md = em.modifiers.new("Sparks", 'PARTICLE_SYSTEM'); ps = md.particle_system.settings; ps.name = v["pre"] + "Sparks"
        ps.count = 260; ps.frame_start = 1; ps.frame_end = 240; ps.lifetime = 14; ps.lifetime_random = 0.5
        ps.normal_factor = 1.6; ps.factor_random = 1.2; ps.tangent_factor = 0.0; ps.object_align_factor = (0, 0, 0.6)
        ps.render_type = 'OBJECT'; ps.instance_object = proto; ps.particle_size = 0.012; ps.size_random = 0.6
        ps.effector_weights.gravity = 0.35; em.show_instancer_for_render = False; em.show_instancer_for_viewport = False
    except Exception as ex: print("sparks skipped", ex)
    # animation: spin, counter-rotating core, precession wobble, combat-mode transformation
    kf(root, "rotation_euler", [(1, (0, 0, 0)), (241, (0, 0, -TAU*12))])
    kf(core, "rotation_euler", [(1, (0, 0, 0)), (241, (0, 0, TAU*4))])
    kf(top, "rotation_euler", [(1, (math.radians(2.0), 0, 0)), (241, (math.radians(2.0), 0, TAU*2))])
    for k in range(nb):
        kf(O(f"ArmorPlate_{k+1}"), "location", [(1, (0, 0, 0)), (96, (0, 0, 0)), (120, (0, 0, 0.035)), (216, (0, 0, 0.035)), (240, (0, 0, 0))], linear=False)
        a = w*(k + (e_rng[0]+e_rng[1])/2); d = (0.03*math.cos(a), 0.03*math.sin(a), 0)
        kf(O(f"AttackEdge_{k+1}"), "location", [(1, (0, 0, 0)), (96, (0, 0, 0)), (120, d), (216, d), (240, (0, 0, 0))], linear=False)
    return v
def render_variant(v, proj, res=(960, 720), samples=64, frame=110, tag=""):
    sc = bpy.context.scene; rim = bpy.data.objects["DZ_Rim_Blue"]; rim.data.color = tuple(0.25 + 0.75*c for c in v["energy"][1])
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100; sc.cycles.samples = samples
    for f in range(max(1, frame-40), frame+1): sc.frame_set(f)
    sc.render.filepath = os.path.join(proj, "renders", v["slug"] + tag + ".png"); bpy.ops.render.render(write_still=True)
def export_variant(v, proj):
    sc = bpy.context.scene; sc.frame_set(1)
    bpy.ops.export_scene.gltf(filepath=os.path.join(proj, "docs", "models", v["slug"] + ".glb"), export_format='GLB', collection=v["coll"],
        export_apply=True, export_animations=False, export_yup=True, export_draco_mesh_compression_enable=True, export_cameras=False, export_lights=False)
def park_variant(v):
    top = bpy.data.objects[v["pre"] + "Top"]; top.location = (v["grid"][0], v["grid"][1], -0.72)
    lcol(v["coll"]).exclude = True
def tri_count(v):
    return sum(len(p.vertices)-2 for o in bpy.data.collections[v["coll"]].objects if o.type == 'MESH' for p in o.data.polygons)
