"""Oxgate Edge Kit: farm-lane mailbox cluster with newspaper tube and 2030 parcel locker.

Run with:  python3 art/build.py kit_mailbox_cluster
Writes mods/base/models/kit_mailbox_cluster.glb and art/data/kit_mailbox_cluster.json.

Built for rural lane junctions along Oxgate's edge (PACK.md, 16 December late afternoon, item 5):
  * Welded steel post-and-crossbar frame (x = -0.35 m) carrying three rural mailboxes of distinct
    ages facing +Z toward the road:
      - West (x = -0.76): old dented rusty-galvanised box (canted, dented roof, drooping faded flag)
      - Middle (x = -0.35): weathered mid-age matte-black rural box with upright red flag
      - East (x = +0.06): crisp brand-new white enamel mailbox with bright red flag
  * Bright amber-yellow newspaper delivery tube strapped beneath the east mailbox.
  * 2030 One Note Different roadside parcel locker on its own separate steel post (x = +0.76 m),
    fitted with a glowing cyan tap/PIN strip and small solar rain cap.
  * One seen part (`kit_mailbox_cluster`), collider (`solid-colonly`) on the welded frame's post only.
  * Origin on ground at middle, +Z to road, <= 400 triangles, nothing thinner than 3 cm.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel_weld": "#43484e",
    "box_dented": "#7a6959",
    "box_mid": "#31353a",
    "box_new": "#edece6",
    "door_dark": "#23262a",
    "flag_old": "#943f35",
    "flag_red": "#c43028",
    "paper_tube": "#d98c2b",
    "locker_body": "#4d5762",
    "locker_trim": "#2c333b",
    "led_cyan": "#36c9c2",
    "solar": "#1d2d45",
}


def rural_mailbox(part, cx, base_y, body_mat, flag_mat, dented=False, flag_up=True):
    """Build a rural mailbox (facing +Z, 0.22 m wide x 0.26 m tall x 0.50 m deep) on `part`."""
    # Lower box wall (prism lets the dented box cant/lean visibly!)
    lean = -0.035 if dented else 0.0
    dent_h = 0.14 if dented else 0.17
    part.prism(
        (cx, 0.0, base_y, 0.22, 0.50),
        (cx + lean, 0.0, base_y + dent_h, 0.22, 0.50),
        body_mat,
    )
    # Arched / bevelled top hood (squashed slightly on the dented box)
    top_h = 0.05 if dented else 0.08
    part.prism(
        (cx + lean, 0.0, base_y + dent_h, 0.22, 0.50),
        (cx + lean * 1.4, 0.0, base_y + dent_h + top_h, 0.11, 0.48),
        body_mat,
    )
    # Front lip / handle on +Z door face
    part.box(bl((cx + lean, base_y + dent_h * 0.55, 0.268)), (0.14, 0.036, 0.04),
             oc.mat("door_dark", COLOURS["door_dark"], rough=0.6))
    # Mail flag on +X side (>= 3.2 cm thick so nothing violates the 3 cm rule)
    if flag_up:
        part.box(bl((cx + lean + 0.128, base_y + 0.18, 0.06)), (0.034, 0.04, 0.16), flag_mat)
        part.box(bl((cx + lean + 0.128, base_y + 0.24, 0.02)), (0.034, 0.09, 0.06), flag_mat)
    else:
        # Drooping bent flag on old dented box
        part.box(bl((cx + lean + 0.128, base_y + 0.10, -0.02)), (0.034, 0.16, 0.04), flag_mat)


def build():
    oc.reset()
    m = {k: oc.mat(k, v, rough=0.45 if k in ("box_new", "solar", "led_cyan") else 0.78)
         for k, v in COLOURS.items()}
    b = Build("kit_mailbox_cluster")

    # 1. Welded steel frame post (x = -0.35 m) — COLLIDER ON FRAME POST ONLY
    b.box((-0.35, 0.525, 0.0), (0.10, 1.05, 0.10), m["steel_weld"], solid=True)
    # Crossbar & two diagonal angle-iron gusset braces
    b.box((-0.35, 1.05, 0.0), (1.16, 0.06, 0.08), m["steel_weld"])
    b.beam((-0.35, 0.74, 0.0), (-0.78, 1.04, 0.0), 0.04, 0.04, m["steel_weld"])
    b.beam((-0.35, 0.74, 0.0), (0.08, 1.04, 0.0), 0.04, 0.04, m["steel_weld"])

    # 2. Three mailboxes of different ages along the crossbar (y_base = 1.08 m)
    rural_mailbox(b.seen, -0.76, 1.08, m["box_dented"], m["flag_old"], dented=True, flag_up=False)
    rural_mailbox(b.seen, -0.35, 1.08, m["box_mid"], m["flag_red"], dented=False, flag_up=True)
    rural_mailbox(b.seen, 0.06, 1.08, m["box_new"], m["flag_red"], dented=False, flag_up=True)

    # 3. Newspaper tube strapped beneath the east end of the welded bar (x = +0.06, y = 0.90 m)
    b.box((0.06, 0.93, 0.02), (0.16, 0.16, 0.44), m["paper_tube"])
    # Recessed dark mouth on +Z front face (stepped cleanly proud, zero flicker)
    b.box((0.06, 0.93, 0.256), (0.11, 0.10, 0.034), m["door_dark"])

    # 4. 2030 Parcel Locker on its own separate steel post (x = +0.78 m)
    lx = 0.78
    b.box((lx, 0.39, 0.0), (0.09, 0.78, 0.09), m["locker_trim"])
    b.box((lx, 1.09, 0.0), (0.46, 0.62, 0.44), m["locker_body"])
    # Front parcel door recess + glowing cyan 2030 tap/PIN strip (+Z)
    b.box((lx, 1.05, 0.236), (0.36, 0.36, 0.034), m["locker_trim"])
    b.box((lx, 1.31, 0.236), (0.28, 0.07, 0.034), m["led_cyan"])
    # Sloped/flush top solar cap seated cleanly at y = 1.40..1.44 m
    b.box((lx, 1.42, 0.0), (0.48, 0.04, 0.46), m["solar"])

    notes = (
        "Oxgate edge farm-lane mailbox cluster (`kit_mailbox_cluster`): welded steel T-post frame "
        "(collider on frame post only) holding three rural mailboxes of different ages (old dented "
        "canted rusty box, mid-age black box, new white enamel box), yellow newspaper tube below, "
        "and a 2030 solar-capped parcel locker with cyan status strip on its own post at x = +0.78 m. "
        "Origin on ground at middle, +Z to road."
    )
    record = oc.export("kit_mailbox_cluster", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_mailbox_cluster", record["size_m"])
    return record


if __name__ == "__main__":
    build()
