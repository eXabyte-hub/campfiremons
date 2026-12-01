#!/usr/bin/env python3
"""Builds the Battle Stadium (asked for on 2026-12-01): kubejs/data/campfiremons/structure/battle_stadium.nbt.

The Battle Tower mod (cobblemon_battle_tower) ships no building. Its config takes a list of arenas, each an anchor
block and a facing, and for every battle it teleports the players to a free arena and back to the terminal afterwards
(battle.tower.battle.BattleArenaService.buildPositions):
  - a solo player stands on the anchor, and co-op players stand 2 blocks either side of it;
  - the trainer stands 10 blocks ahead of the anchor, in the facing direction, turned to face the players.

Our own design, in Poke Ball colours: an open-air oval stadium, so Dynamaxed and Gigantamaxed Pokemon have the sky
over them, with a main court in the middle and a smaller court either side (three battles at once). White, black and
red stands read as a Poke Ball from above; a giant Poke Ball stands on the north stand. Power Spots at both ends of the
main court cover all three courts (Mega Showdown's Dynamax needs one within 20 blocks). Healers, PCs and a terminal
stand by the north tunnel, and tunnels at the four ends let players walk in and watch.

It is built to stand in the sea: a deck runs round the outside, broken where the four tunnels come out, and once it's
placed, server_scripts/campfiremons/battle_stadium.js drops quartz pillars from under the deck to the sea bed. Place it
with  /place template campfiremons:battle_stadium <x> <y> <z>  (no rotation; <y> is the
base layer, the first block above the water, and the field and deck are one above that). Outside the oval the template
is structure void, so the corners keep whatever is there; inside it, everything from the base layer up is replaced.
The arena anchors, relative to that corner, are printed at the end and go in
config/cobblemon_battle_tower/config.json with facing "south".

  python3 tools/gen_battle_stadium.py
"""
import gzip
import io
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'kubejs/data/campfiremons/structure/battle_stadium.nbt'
DATA_VERSION = 3955  # Minecraft 1.21.1

FA, FB = 26, 28          # the field's semi-axes, across (x) and along (z)
ROWS = 10                # rows of seats; row n stands n+1 blocks above the field
WALL_TOP = ROWS + 4      # top of the outer wall, above the field
APRON = 5                # the deck round the outside, so it can stand out in the water
WALL_RING = FA + ROWS + 1.5
DECK_RING = WALL_RING + APRON
CX, CZ = FA + ROWS + 2 + APRON, FB + ROWS + 2 + APRON
W, L = 2 * CX + 1, 2 * CZ + 1
G = 1                    # y of the field; y 0 is the ground under it
SIDE_DX = 17             # side courts' centres, either side of the main court
COURTS = [('main', 0, 7, 10, 3), ('west', -SIDE_DX, 4, 8, 2), ('east', SIDE_DX, 4, 8, 2)]  # id, dx, half-width, half-length, ball radius
PLAYER_DZ = -5           # players stand 5 north of a court's centre, the trainer 5 south (10 ahead, facing south)

blocks = {}   # (x, y, z) -> (name, props); a name of None means air


def put(x, y, z, name, **props):
    blocks[(x, y, z)] = (None if name is None else name if ':' in name else 'minecraft:' + name, props)


def box(x0, y0, z0, x1, y1, z1, name, **props):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                put(x, y, z, name, **props)


def ring(x, z):
    """How far out from the middle (x, z) is, in blocks across: FA at the field's edge."""
    return math.sqrt(((x - CX) / FA) ** 2 + ((z - CZ) / FB) ** 2) * FA


def outer(x, z):
    """Inside the outer wall."""
    return ring(x, z) <= WALL_RING


def on_deck(x, z):
    return WALL_RING < ring(x, z) <= DECK_RING


def at_tunnel(x, z, half=1):
    return abs(x - CX) <= half or abs(z - CZ) <= half


def ball_disc(cx, y, cz, r):
    """A Poke Ball lying on the floor: the red half towards the players (north), white towards the trainer."""
    for x in range(cx - r, cx + r + 1):
        for z in range(cz - r, cz + r + 1):
            d2 = (x - cx) ** 2 + (z - cz) ** 2
            if d2 > r * r + r:
                continue
            put(x, y, z, 'black_concrete' if z == cz or d2 <= 2 else 'red_concrete' if z < cz else 'white_concrete')
    put(cx, y, cz, 'white_concrete')


def build_bowl():
    for x in range(W):
        for z in range(L):
            if not outer(x, z):
                continue
            d = ring(x, z)
            put(x, 0, z, 'dirt' if d <= FA else 'polished_andesite')
            if d <= FA:
                put(x, G, z, 'grass_block', snowy='false')
                top = G
            elif d <= FA + ROWS:
                n = int(d - FA)            # row 0 at the front
                top = G + n + 1
                for y in range(G, top):
                    put(x, y, z, 'polished_andesite')
                put(x, top, z, 'white_concrete' if n < 4 else 'black_concrete' if n == 4 else 'red_concrete')
                if n == 0:                 # a low wall round the field
                    put(x, G + 1, z, 'white_concrete')
                    put(x, G + 2, z, 'black_concrete')
                    top = G + 2
            else:                          # the outer wall
                for y in range(G, G + WALL_TOP):
                    put(x, y, z, 'red_concrete' if y > G + ROWS - 1 else 'white_concrete' if y > G + 3 else 'quartz_bricks')
                put(x, G + WALL_TOP, z, 'black_concrete')
                top = G + WALL_TOP
            for y in range(top + 1, G + WALL_TOP + 1):   # clear the air above, inside the oval
                put(x, y, z, None)
    # The deck: quartz on an andesite underside, a red parapet round the edge with lanterns on it, and gaps five wide
    # where the tunnels come out, for docks or bridges
    for x in range(W):
        for z in range(L):
            if not on_deck(x, z):
                continue
            put(x, 0, z, 'polished_andesite')
            put(x, G, z, 'smooth_quartz')
            for y in range(G + 1, G + WALL_TOP + 1):
                put(x, y, z, None)
            if ring(x, z) > DECK_RING - 1 and not at_tunnel(x, z, 2):
                put(x, G + 1, z, 'red_concrete')
                if (x + z) % 8 == 0:
                    put(x, G + 2, z, 'lantern', hanging='false', waterlogged='false')
    # Tunnels through the stands at the four ends, three wide and three high
    for x in range(W):
        for z in range(L):
            if outer(x, z) and ring(x, z) > FA and (abs(x - CX) <= 1 or abs(z - CZ) <= 1):
                put(x, G, z, 'polished_blackstone_bricks')
                roofed = blocks.get((x, G + 4, z), (None,))[0] is not None
                for y in range(G + 1, G + 4):
                    put(x, y, z, None)
                if roofed:
                    put(x, G + 4, z, 'polished_blackstone_bricks')
    # Lanterns either side of each tunnel mouth
    for dx, dz in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        for s in (-2, 2):
            for t in range(0, 40):
                x, z = CX + dx * t + (s if dx == 0 else 0), CZ + dz * t + (s if dz == 0 else 0)
                if ring(x, z) > FA:
                    put(x - dx, G + 1, z - dz, 'lantern', hanging='false', waterlogged='false')
                    break


def build_court(cid, dx, hw, hl, r):
    cx, cz = CX + dx, CZ
    a, b = ('green_concrete', 'lime_concrete') if cid == 'main' else ('lime_concrete', 'green_concrete')
    for x in range(cx - hw, cx + hw + 1):
        for z in range(cz - hl, cz + hl + 1):
            edge = abs(x - cx) == hw or abs(z - cz) == hl or z == cz
            put(x, G, z, 'white_concrete' if edge else a if (z // 2) % 2 else b)
    ball_disc(cx, G, cz, r)
    pz, nz = cz + PLAYER_DZ, cz + PLAYER_DZ + 10
    box(cx - 2, G, pz - 1, cx + 2, G, pz, 'red_concrete')
    box(cx - 2, G, nz, cx + 2, G, nz + 1, 'blue_concrete')
    put(cx, G, pz, 'white_concrete')
    put(cx, G, nz, 'white_concrete')
    return cx, G + 1, pz


def build_field_edge():
    # Power Spots on quartz plinths at both ends of the main court: each is within 20 blocks of all three courts
    for z in (CZ - 12, CZ + 12):
        put(CX, G, z, 'quartz_bricks')
        put(CX, G + 1, z, 'mega_showdown:power_spot')
    # By the north tunnel: healers to the west, PCs to the east, the terminal in front
    zf = CZ - FB + 2
    for x in (CX - 5, CX - 4, CX - 3):
        put(x, G + 1, zf, 'cobblemon:healing_machine', facing='south', natural='false', charge='0')
    for x in (CX + 3, CX + 4, CX + 5):
        put(x, G + 1, zf, 'cobblemon:pc', facing='south', part='bottom', on='false')
        put(x, G + 2, zf, 'cobblemon:pc', facing='south', part='top', on='false')
    box(CX - 1, G, zf + 2, CX + 1, G, zf + 4, 'quartz_bricks')
    put(CX, G + 1, zf + 3, 'cobblemon_battle_tower:holo_battle_tower')


def build_floodlights():
    for sx in (-1, 1):
        for sz in (-1, 1):
            fx = round(CX + sx * (WALL_RING + 2.5) * 0.7071)    # on the deck, on the diagonals
            fz = round(CZ + sz * (WALL_RING + 2.5) * FB / FA * 0.7071)
            for y in range(G, G + 26):
                put(fx, y, fz, 'quartz_pillar', axis='y')
            box(fx - 1, G + 26, fz - 1, fx + 1, G + 27, fz + 1, 'sea_lantern')


def build_big_ball():
    """A Poke Ball two blocks thick standing on the north wall, its button facing the field."""
    r = 8
    bz = min(z for z in range(L) if outer(CX, z))
    by = G + WALL_TOP + r
    box(CX - 3, G, bz, CX + 3, G + WALL_TOP, bz + 1, 'quartz_bricks')
    for x in range(CX - r, CX + r + 1):
        for y in range(by - r, by + r + 1):
            dx, dy = x - CX, y - by
            d2 = dx * dx + dy * dy
            if d2 > r * r + r:
                continue
            front = 'white_concrete' if d2 == 0 else 'black_concrete' if d2 <= 6 or dy == 0 else \
                'red_concrete' if dy > 0 else 'white_concrete'
            back = 'black_concrete' if dy == 0 else 'red_concrete' if dy > 0 else 'white_concrete'
            put(x, y, bz + 1, front)
            put(x, y, bz, back)


# --- NBT ---------------------------------------------------------------------------------------------------------

TAG_END, TAG_INT, TAG_STRING, TAG_LIST, TAG_COMPOUND = 0, 3, 8, 9, 10


def w_str(out, s):
    b = s.encode('utf-8')
    out.write(struct.pack('>H', len(b)) + b)


def w_payload(out, tag, value):
    if tag == TAG_INT:
        out.write(struct.pack('>i', value))
    elif tag == TAG_STRING:
        w_str(out, value)
    elif tag == TAG_LIST:
        elem_tag, items = value
        out.write(struct.pack('>bi', elem_tag if items else TAG_END, len(items)))
        for it in items:
            w_payload(out, elem_tag, it)
    elif tag == TAG_COMPOUND:
        for name, (t, v) in value.items():
            out.write(struct.pack('>b', t))
            w_str(out, name)
            w_payload(out, t, v)
        out.write(b'\x00')


def write_nbt(path):
    """Positions not in `blocks` are structure void: placing the template leaves them alone."""
    size = (W, max(y for _, y, _ in blocks) + 1, L)
    palette, index, entries = [], {}, []
    for (x, y, z), (name, props) in sorted(blocks.items(), key=lambda kv: (kv[0][1], kv[0][2], kv[0][0])):
        name = name or 'minecraft:air'
        key = (name, tuple(sorted(props.items())))
        if key not in index:
            index[key] = len(palette)
            pal = {'Name': (TAG_STRING, name)}
            if props:
                pal['Properties'] = (TAG_COMPOUND, {k: (TAG_STRING, str(v)) for k, v in sorted(props.items())})
            palette.append(pal)
        entries.append({'state': (TAG_INT, index[key]), 'pos': (TAG_LIST, (TAG_INT, [x, y, z]))})
    root = {
        'DataVersion': (TAG_INT, DATA_VERSION),
        'size': (TAG_LIST, (TAG_INT, list(size))),
        'palette': (TAG_LIST, (TAG_COMPOUND, palette)),
        'blocks': (TAG_LIST, (TAG_COMPOUND, entries)),
        'entities': (TAG_LIST, (TAG_COMPOUND, [])),
    }
    buf = io.BytesIO()
    buf.write(struct.pack('>b', TAG_COMPOUND))
    w_str(buf, '')
    w_payload(buf, TAG_COMPOUND, root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gzip.compress(buf.getvalue(), mtime=0))
    return size


def build():
    build_bowl()
    anchors = [(cid, build_court(cid, dx, hw, hl, r)) for cid, dx, hw, hl, r in COURTS]
    build_field_edge()
    build_floodlights()
    build_big_ball()
    return anchors


def main():
    anchors = build()
    size = write_nbt(OUT)
    solid = sum(1 for v in blocks.values() if v[0])
    print(f'wrote {OUT.relative_to(ROOT)}: {size[0]}x{size[1]}x{size[2]}, {solid} blocks')
    print('arena anchors relative to the placement corner (facing south):')
    for cid, (x, y, z) in anchors:
        print(f'  {cid}: +{x} +{y} +{z}')


if __name__ == '__main__':
    main()
