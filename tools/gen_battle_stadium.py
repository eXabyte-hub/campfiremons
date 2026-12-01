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

It stands on its own island out in the sea: grass round the stadium with a few hills, oak and palm trees, flowers and
boulders, a sandy beach all round, dirt paths from the four tunnels down to the beach, and a pier on the north side.
The template only holds the island above the water; once it's placed, server_scripts/campfiremons/battle_stadium.js
fills it in below, down to the sea bed, with a sandy slope round it under the water (the depth varies, so the template
can't). Place it with  /place template campfiremons:battle_stadium <x> <y> <z>  (no rotation; <y> is one below the
water's top layer, y 61 in a normal ocean: the template's bottom layer is a footing under the water (see FOOTING), and
the beach's edge is level with the sea on top of it; the field is five above the water, and the ground slopes down
from the stadium to the beach).
Outside the island the template is structure void, so the sea round it stays as it is; on the island, everything
from the water's top layer up is replaced.
The arena anchors, relative to that corner, are printed at the end and go in
config/cobblemon_battle_tower/config.json with facing "south".

  python3 tools/gen_battle_stadium.py
"""
import gzip
import io
import json
import math
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'kubejs/data/campfiremons/structure/battle_stadium.nbt'
DATA_VERSION = 3955  # Minecraft 1.21.1

FA, FB = 26, 28          # the field's semi-axes, across (x) and along (z)
ROWS = 10                # rows of seats; row n stands n+1 blocks above the field
WALL_TOP = ROWS + 4      # top of the outer wall, above the field
WALL_RING = FA + ROWS + 1.5
ISLAND = 27              # how far the island's shore is from the wall, on average
BEACH = ((3, 0), (8, 1), (12, 2))   # the beach in from the shore: (up to this far in, sand at this y); level with the
                                    # water at its edge, then two gentle steps up to the grass
BEACH_DRY = BEACH[-1][0]
VILLAGE_BULGE, VILLAGE_SPREAD = 12, 0.55   # the island reaches this much further out on the north side, for the
                                           # village, fading over this angle either side (radians)
SHORE_MAX = WALL_RING + ISLAND + 5.3   # the furthest the shore wobbles out (shore()), but for the bulge
SHORE_MAX_N = SHORE_MAX + VILLAGE_BULGE
PIER = 10                # the pier's length past the shore, north of the north tunnel
CX, CZ = math.ceil(SHORE_MAX) + 2, math.ceil(SHORE_MAX_N * FB / FA) + PIER + 2   # room for the pier to the north
W, L = 2 * CX + 1, CZ + math.ceil(SHORE_MAX * FB / FA) + 3
G = 5                    # y of the field and the grass at the stadium's foot; y 0 is level with the water's surface
SIDE_DX = 17             # side courts' centres, either side of the main court
COURTS = [('main', 0, 7, 10, 3), ('west', -SIDE_DX, 4, 8, 2), ('east', SIDE_DX, 4, 8, 2)]  # id, dx, half-width, half-length, ball radius
PLAYER_DZ = -5           # players stand 5 north of a court's centre, the trainer 5 south (10 ahead, facing south)

blocks = {}   # (x, y, z) -> (name, props); a name of None means air
block_nbt = {}  # (x, y, z) -> block entity NBT (signs)
entities = []   # ((x, y, z), entity NBT): the Poke Mart's merchant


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


def angle(x, z):
    return math.atan2((z - CZ) / FB, (x - CX) / FA)


def shore(t):
    """The shore's ring at angle t: a wobbly oval, so it looks like an island and not a disc, reaching further out on
    the north side (angle -pi/2) for the village."""
    north = (t + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi
    return WALL_RING + ISLAND + 2.5 * math.sin(3 * t + 1.0) + 1.8 * math.sin(5 * t + 2.3) + \
        1.0 * math.sin(9 * t + 0.7) + VILLAGE_BULGE * math.exp(-(north / VILLAGE_SPREAD) ** 2)


def on_island(x, z):
    """Land outside the stadium's wall."""
    r = ring(x, z)
    return WALL_RING < r <= shore(angle(x, z))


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
            for y in range(0, G):
                put(x, y, z, 'dirt' if d <= FA else 'polished_andesite')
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


def floodlight_spots():
    """Just outside the wall, on the diagonals."""
    return [(round(CX + sx * (WALL_RING + 2.5) * 0.7071), round(CZ + sz * (WALL_RING + 2.5) * FB / FA * 0.7071))
            for sx in (-1, 1) for sz in (-1, 1)]


def build_floodlights():
    for fx, fz in floodlight_spots():
        for y in range(G, G + 26):
            put(fx, y, fz, 'quartz_pillar', axis='y')
        box(fx - 1, G + 26, fz - 1, fx + 1, G + 27, fz + 1, 'sea_lantern')


def build_big_ball():
    """A Poke Ball two blocks thick standing on the north wall, its button facing the field."""
    r = 8
    bz = min(z for z in range(L) if outer(CX, z))
    by = G + WALL_TOP + r
    box(CX - 3, G, bz, CX + 3, G + WALL_TOP, bz + 1, 'quartz_bricks')
    box(CX - 1, G + 1, bz, CX + 1, G + 3, bz + 1, None)    # the north tunnel comes out through it
    box(CX - 1, G, bz, CX + 1, G, bz + 1, 'polished_blackstone_bricks')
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


# --- The island ------------------------------------------------------------------------------------------------

# Hills on the grass between the wall and the beach: (angle in degrees, height), kept off the paths and floodlights
HILLS = [(25, 3), (68, 4), (112, 2), (158, 3), (203, 4), (337, 4)]   # none on the north side, where the town is
HILL_RING, HILL_R = WALL_RING + 8, 7
FLOWERS = ['dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet']
LEAVES = {'persistent': 'true', 'distance': '1', 'waterlogged': 'false'}


def on_ring(r, t):
    """The block at ring r, angle t."""
    return round(CX + r * math.cos(t)), round(CZ + r * FB / FA * math.sin(t))


def path_dist(x, z):
    """How far (x, z) is from the middle of the nearest path (they run straight out from the four tunnels)."""
    return min(abs(x - CX), abs(z - CZ))


def to_shore(x, z):
    return shore(angle(x, z)) - ring(x, z)


def smooth_ground(x, z):
    """The ground falling away smoothly from the stadium's foot (G) to the top of the beach."""
    top_of_beach = BEACH[-1][1]
    u = min(1, max(0, (to_shore(x, z) - BEACH_DRY) / max(1, shore(angle(x, z)) - WALL_RING - BEACH_DRY)))
    return top_of_beach + (G - top_of_beach) * u * u * (3 - 2 * u)


# The village, on the north side round the path up from the pier: a lane across it east-west, crossing the path at a
# plaza with a well; the Pokemon Centre and Poke Mart north of the lane, cottages, a farm. Offsets are from the
# stadium's middle (dx, dz; north is -dz). Houses and the farm stand on flat pads (their footprint and two round it) at
# the ground's height in their middle; the lane and plaza follow the ground.
LANE_DZ = -52
PLAZA = (-3, -55, 3, -49)          # dx0, dz0, dx1, dz1
# (kind, (dx0, dz0, dx1, dz1), door side, wall height): roofs run east-west, so houses are wider than deep
HOUSES = [
    ('centre', (-15, -62, -6, -56), 'south', 4),
    ('mart', (6, -61, 15, -56), 'south', 4),
    ('cottage', (-16, -48, -10, -44), 'north', 3),
    ('cottage', (10, -48, 16, -44), 'north', 3),
    ('cottage', (-27, -48, -21, -43), 'north', 3),
]
FARM = (19, -46, 26, -41)


def abs_rect(r):
    return CX + r[0], CZ + r[1], CX + r[2], CZ + r[3]


def door_cols(kind, x0, x1):
    mid = (x0 + x1) // 2
    return [mid, mid + 1] if kind in ('centre', 'mart') else [mid]


def village_pads():
    """(x0, z0, x1, z1, height) for each house and the farm, two blocks round their footprint."""
    pads = []
    for _, r, _, _ in HOUSES + [('farm', FARM, None, None)]:
        x0, z0, x1, z1 = abs_rect(r)
        pads.append((x0 - 2, z0 - 2, x1 + 2, z1 + 2, round(smooth_ground((x0 + x1) // 2, (z0 + z1) // 2))))
    return pads


def village_walks():
    """Cells of path from each house's door to the lane: three wide (four for double doors)."""
    walks = set()
    for kind, r, side, _ in HOUSES:
        x0, z0, x1, z1 = abs_rect(r)
        cols = door_cols(kind, x0, x1)
        lane = CZ + LANE_DZ
        z_from, z_to = (z1 + 1, lane) if side == 'south' else (lane, z0 - 1)
        for x in range(cols[0] - 1, cols[-1] + 2):
            for z in range(min(z_from, z_to), max(z_from, z_to) + 1):
                walks.add((x, z))
    return walks


VILLAGE_WALKS = None


def path_block(x, z):
    """Village paths: mostly path blocks, some coarse dirt and gravel."""
    roll = (x * 73856093 ^ z * 19349663) % 100
    return 'dirt_path' if roll < 72 else 'coarse_dirt' if roll < 88 else 'gravel'


def in_village(x, z, gap=0):
    """On a house or farm pad, the plaza or the lane (or within gap of one)."""
    dx, dz = x - CX, z - CZ
    if PLAZA[0] - gap <= dx <= PLAZA[2] + gap and PLAZA[1] - gap <= dz <= PLAZA[3] + gap:
        return True
    if abs(dz - LANE_DZ) <= 1 + gap and to_shore(x, z) >= BEACH_DRY:
        return True
    return any(x0 - gap <= x <= x1 + gap and z0 - gap <= z <= z1 + gap for x0, z0, x1, z1, _ in village_pads())


def village_surface(x, z):
    """(y, block) for village ground, or None: pads are flat grass (path where a walk crosses), the plaza and lane path."""
    global VILLAGE_WALKS
    if VILLAGE_WALKS is None:
        VILLAGE_WALKS = village_walks()
    dx, dz = x - CX, z - CZ
    lane = abs(dz - LANE_DZ) <= 1 or (x, z) in VILLAGE_WALKS
    for x0, z0, x1, z1, h in village_pads():
        if x0 <= x <= x1 and z0 <= z <= z1:
            return h, path_block(x, z) if lane else 'grass_block'
    if (PLAZA[0] <= dx <= PLAZA[2] and PLAZA[1] <= dz <= PLAZA[3]) or abs(dz - LANE_DZ) <= 1 or \
            (x, z) in VILLAGE_WALKS:
        return round(smooth_ground(x, z)), path_block(x, z)
    return None


def town_pad(x, z, gap=0):
    """Kept for the callers that keep trees, lights and flowers out of the village."""
    return in_village(x, z, gap)


def surface(x, z):
    """(y, block) of the island's top at (x, z): beach by the water, grass with hills inland, paths from the tunnels."""
    d = to_shore(x, z)
    for upto, y in BEACH:
        if d < upto:
            return y, 'sand'
    ground = smooth_ground(x, z)
    village = village_surface(x, z)
    if village:
        return village
    if path_dist(x, z) <= 1:
        return round(ground), path_block(x, z)
    h = 0
    for deg, height in HILLS:
        hx, hz = CX + HILL_RING * math.cos(math.radians(deg)), CZ + HILL_RING * FB / FA * math.sin(math.radians(deg))
        dist = math.hypot(x - hx, z - hz)
        if dist < HILL_R:
            h = max(h, height * (1 - (dist / HILL_R) ** 2))
    h *= min(1, max(0, (d - BEACH_DRY) / 3))  # down to the beach
    if path_dist(x, z) <= 3 or in_village(x, z, 3):
        h = 0
    return round(ground + h), 'grass_block'


def free(x, y, z):
    return blocks.get((x, y, z), (None,))[0] is None


def build_island():
    for x in range(W):
        for z in range(L):
            if not on_island(x, z):
                continue
            h, top = surface(x, z)
            for y in range(0, h):
                put(x, y, z, 'sand' if top == 'sand' else 'dirt')
            put(x, h, z, top, **({'snowy': 'false'} if top == 'grass_block' else {}))
            for y in range(h + 1, G + WALL_TOP + 1):    # clear whatever was there
                put(x, y, z, None)


def build_pier():
    """North of the north tunnel: planks a block above the water, from where the beach steps up out over the sea, posts
    that go down to the sea bed once it's placed (the server script fills stripped spruce log columns down), fence
    rails and lanterns at the end."""
    zs = min(z for z in range(L) if on_island(CX, z))       # the shore
    end = zs - PIER
    for z in range(end, zs + BEACH[0][0]):
        for x in (CX - 1, CX, CX + 1):
            put(x, 1, z, 'spruce_planks')
        over_water = z < zs
        post = over_water and ((zs - 1 - z) % 4 == 0 or z == end)
        for x in (CX - 2, CX + 2):
            if post:
                for y in (0, 1, 2):
                    put(x, y, z, 'stripped_spruce_log', axis='y')
            elif over_water:
                put(x, 2, z, 'spruce_fence', north='true', south='true', east='false', west='false', waterlogged='false')
    for x in (CX - 2, CX + 2):
        put(x, 3, end, 'lantern', hanging='false', waterlogged='false')
    return zs, end


def build_path_lights():
    for x in range(W):
        for z in range(L):
            if not on_island(x, z) or path_dist(x, z) != 3 or max(abs(x - CX), abs(z - CZ)) % 6:
                continue
            h, top = surface(x, z)
            if top == 'grass_block' and ring(x, z) > WALL_RING + 2 and not town_pad(x, z, 1):
                put(x, h + 1, z, 'spruce_fence', north='false', south='false', east='false', west='false', waterlogged='false')
                put(x, h + 2, z, 'lantern', hanging='false', waterlogged='false')


def oak(x, z, rng):
    h, _ = surface(x, z)
    th = rng.choice((4, 5, 5))
    for dy in range(1, th + 1):
        put(x, h + dy, z, 'oak_log', axis='y')
    for dy, rad in ((th - 1, 2), (th, 2), (th + 1, 1), (th + 2, 1)):
        for dx in range(-rad, rad + 1):
            for dz in range(-rad, rad + 1):
                corner = abs(dx) == rad and abs(dz) == rad
                if (dx or dz or dy > th) and not (corner and (rad == 1 and dy == th + 2 or rng.random() < 0.6)):
                    if free(x + dx, h + dy, z + dz):
                        put(x + dx, h + dy, z + dz, 'oak_leaves', **LEAVES)


def palm(x, z, rng):
    """A jungle-log trunk leaning away from the stadium, with drooping fronds."""
    h, _ = surface(x, z)
    t = angle(x, z)
    lx, lz = (round(math.cos(t)), 0) if abs(math.cos(t)) > abs(math.sin(t)) else (0, round(math.sin(t)))
    th = rng.choice((5, 6))
    px, pz = x, z
    for dy in range(1, th + 1):
        if dy == 3 or dy == th - 1:
            px, pz = px + lx, pz + lz
        put(px, h + dy, pz, 'jungle_log', axis='y')
    top = h + th
    put(px, top + 1, pz, 'jungle_leaves', **LEAVES)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        reach = 2 if dx and dz else 3
        for k in range(1, reach + 1):
            y = top + 1 if k < reach else top
            if free(px + dx * k, y, pz + dz * k):
                put(px + dx * k, y, pz + dz * k, 'jungle_leaves', **LEAVES)


def boulder(x, z, rng):
    h, _ = surface(x, z)
    stones = ('cobblestone', 'mossy_cobblestone', 'andesite', 'stone')
    for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)):
        if on_island(x + dx, z + dz) and rng.random() < 0.85:
            put(x + dx, h + 1, z + dz, rng.choice(stones))
    if rng.random() < 0.5:
        put(x, h + 2, z, rng.choice(stones))


def build_greenery():
    import random
    rng = random.Random(2026)
    lights = floodlight_spots()
    trees = []

    def clear_of(x, z, spots, gap):
        return all(math.hypot(x - a, z - b) >= gap for a, b in spots)

    # Oaks on the grass, palms on the dry sand above the beach, boulders by the water
    for i in range(0, 360, 6):
        t = math.radians(i + rng.random() * 5)
        if rng.random() < 0.6:
            x, z = on_ring(WALL_RING + 3 + rng.random() * (ISLAND - BEACH_DRY - 5), t)
            if surface(x, z)[1] == 'grass_block' and path_dist(x, z) >= 5 and clear_of(x, z, lights, 4) and \
                    not town_pad(x, z, 3) and \
                    clear_of(x, z, trees, 5):
                oak(x, z, rng)
                trees.append((x, z))
    for i in range(0, 360, 13):
        t = math.radians(i + rng.random() * 8)
        if rng.random() < 0.45:
            x, z = on_ring(shore(t) - BEACH_DRY + 1.5 - rng.random(), t)
            if surface(x, z) == (BEACH[-1][1], 'sand') and path_dist(x, z) >= 4 and not town_pad(x, z, 3) and \
                    clear_of(x, z, trees, 5):
                palm(x, z, rng)
                trees.append((x, z))
    for i in range(0, 360, 17):
        t = math.radians(i + rng.random() * 10)
        if rng.random() < 0.35:
            x, z = on_ring(shore(t) - 2 - rng.random() * 2, t)
            if surface(x, z)[1] == 'sand' and path_dist(x, z) >= 4 and clear_of(x, z, trees, 3):
                boulder(x, z, rng)
    # Grass and flowers
    for x in range(W):
        for z in range(L):
            if not on_island(x, z):
                continue
            h, top = surface(x, z)
            if blocks.get((x, h, z), (None,))[0] != 'minecraft:grass_block' or not free(x, h + 1, z) or \
                    ring(x, z) < WALL_RING + 1:
                continue
            roll = rng.random()
            if roll < 0.2:
                put(x, h + 1, z, 'short_grass')
            elif roll < 0.25:
                put(x, h + 1, z, rng.choice(FLOWERS))


# --- The village -------------------------------------------------------------------------------------------------

def sign_text(*lines):
    msgs = [json.dumps({'text': t}) for t in (list(lines) + ['', '', '', ''])[:4]]
    side = lambda m: (TAG_COMPOUND, {'messages': (TAG_LIST, (TAG_STRING, m)), 'color': (TAG_STRING, 'black'),
                                     'has_glowing_text': (TAG_BYTE, 0)})
    return {'id': (TAG_STRING, 'minecraft:sign'), 'front_text': side(msgs),
            'back_text': side([json.dumps({'text': ''})] * 4), 'is_waxed': (TAG_BYTE, 1)}


OPPOSITE = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
# kind -> (log, wall, roof stairs, roof block, floor, door)
HOUSE_STYLES = {
    'centre': ('spruce_log', 'white_concrete', 'red_nether_brick_stairs', 'red_nether_bricks', None, 'spruce_door'),
    'mart': ('spruce_log', 'white_concrete', 'dark_prismarine_stairs', 'dark_prismarine', None, 'spruce_door'),
    'cottage': ('oak_log', 'oak_planks', 'spruce_stairs', 'spruce_planks', 'spruce_planks', 'oak_door'),
}
COTTAGE_LOOKS = [('oak_log', 'oak_planks', 'spruce_stairs', 'spruce_planks'),
                 ('spruce_log', 'spruce_planks', 'dark_oak_stairs', 'dark_oak_planks'),
                 ('oak_log', 'birch_planks', 'spruce_stairs', 'spruce_planks'),
                 ('stripped_oak_log', 'oak_planks', 'dark_oak_stairs', 'dark_oak_planks')]


def house(kind, rect, side, wall_h, look=None):
    """A village house: a cobblestone base, log corners and a log beam round the top of the walls, plank or white walls
    with glass-pane windows, a wooden door (double for the Centre and Mart) facing the lane, and a pitched roof of
    stairs running east-west with a one-block overhang and the gable ends filled in. Returns (x0, z0, x1, z1, floor y)."""
    x0, z0, x1, z1 = abs_rect(rect)
    log, wall, stairs, ridge, floor, door = HOUSE_STYLES[kind]
    if look:
        log, wall, stairs, ridge = look
        floor = ridge
    h = round(smooth_ground((x0 + x1) // 2, (z0 + z1) // 2))
    door_z = z1 if side == 'south' else z0
    cols = door_cols(kind, x0, x1)
    top = h + wall_h
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            for y in range(0, h):
                put(x, y, z, 'cobblestone' if edge else 'dirt')
            put(x, h, z, 'cobblestone' if edge else (floor or 'white_concrete'))
            for y in range(h + 1, top + 1):
                corner = x in (x0, x1) and z in (z0, z1)
                if not edge:
                    put(x, y, z, None)
                elif corner:
                    put(x, y, z, log, axis='y')
                elif y == top:
                    put(x, y, z, log, axis='x' if z in (z0, z1) else 'z')
                elif y in (h + 2, h + 3) and y < top and ((x - x0) % 2 if z in (z0, z1) else (z - z0) % 2) and \
                        not (z == door_z and cols[0] - 1 <= x <= cols[-1] + 1):
                    ew = z in (z0, z1)
                    put(x, y, z, 'glass_pane', east=str(ew).lower(), west=str(ew).lower(), north=str(not ew).lower(),
                        south=str(not ew).lower(), waterlogged='false')
                else:
                    put(x, y, z, wall)
    # The door, facing the lane
    for i, x in enumerate(cols):
        hinge = 'left' if i == 0 else 'right'
        if side == 'north':
            hinge = 'right' if i == 0 else 'left'
        for y, half in ((h + 1, 'lower'), (h + 2, 'upper')):
            put(x, y, door_z, door, facing=OPPOSITE[side], half=half, hinge=hinge, open='false', powered='false')
        put(x, h + 3, door_z, wall) if h + 3 < top else None
    # The roof: rows of stairs up from each side, a ridge where they meet, gable ends filled in under them
    zn, zs, y = z0 - 1, z1 + 1, top + 1
    while zn <= zs:
        for x in range(x0 - 1, x1 + 2):
            if zn == zs:
                put(x, y, zn, ridge)
            else:
                put(x, y, zn, stairs, facing='south', half='bottom', shape='straight', waterlogged='false')
                put(x, y, zs, stairs, facing='north', half='bottom', shape='straight', waterlogged='false')
        for x in (x0, x1):
            for z in range(zn + 1, zs):
                put(x, y, z, wall)
        for x in range(x0 + 1, x1):
            for z in range(zn + 1, zs):
                put(x, y, z, None)
        zn, zs, y = zn + 1, zs - 1, y + 1
    return x0, z0, x1, z1, h


def house_sign(x0, z0, x1, z1, h, kind, side, top_y, *lines):
    cols = door_cols(kind, x0, x1)
    z = (z1 + 1) if side == 'south' else (z0 - 1)
    put(cols[0], top_y, z, 'spruce_wall_sign', facing=side, waterlogged='false')
    block_nbt[(cols[0], top_y, z)] = sign_text(*lines)


def build_centre(rect, side, wall_h):
    x0, z0, x1, z1, h = house('centre', rect, side, wall_h)
    house_sign(x0, z0, x1, z1, h, 'centre', side, h + wall_h - 1, '', 'Pokémon', 'Centre')
    xm = (x0 + x1) // 2
    ball_disc(xm, h, (z0 + z1) // 2, 2)
    back = z0 + 2 if side == 'south' else z1 - 2
    for x in range(xm - 3, xm + 5):
        put(x, h + 1, back, 'quartz_bricks')
    for x in (xm - 2, xm, xm + 2):
        put(x, h + 1, back, 'cobblemon:healing_machine', facing=side, natural='false', charge='0')
    put(xm + 4, h + 2, back, 'lantern', hanging='false', waterlogged='false')
    put(xm - 3, h + 2, back, 'lantern', hanging='false', waterlogged='false')
    for z in (z0 + 2, z0 + 4):
        put(x0 + 1, h + 1, z, 'cobblemon:pc', facing='east', part='bottom', on='false')
        put(x0 + 1, h + 2, z, 'cobblemon:pc', facing='east', part='top', on='false')
    for z in range(z0 + 2, z1 - 1):
        put(x1 - 1, h + 1, z, 'spruce_stairs', facing='east', half='bottom', shape='straight', waterlogged='false')


def build_mart(rect, side, wall_h):
    x0, z0, x1, z1, h = house('mart', rect, side, wall_h)
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            put(x, h, z, 'light_blue_concrete' if (x + z) % 2 else 'white_concrete')
    house_sign(x0, z0, x1, z1, h, 'mart', side, h + wall_h - 1, '', 'Poké Mart')
    xm = (x0 + x1) // 2
    back = z0 + 2 if side == 'south' else z1 - 2
    for x in range(xm - 2, xm + 4):
        put(x, h + 1, back, 'smooth_quartz')
    put(xm - 2, h + 2, back, 'lantern', hanging='false', waterlogged='false')
    for z in range(z0 + 2, z1 - 1):
        for x in (x0 + 1, x1 - 1):
            put(x, h + 1, z, 'barrel', facing='up', open='false')
            if z % 2:
                put(x, h + 2, z, 'barrel', facing='up', open='false')
    behind = back - 1 if side == 'south' else back + 1
    entities.append(((xm, h + 1, behind), {
        'id': (TAG_STRING, 'cobbledollars:cobble_merchant'),
        'NoAI': (TAG_BYTE, 1), 'PersistenceRequired': (TAG_BYTE, 1), 'Invulnerable': (TAG_BYTE, 1),
        'Silent': (TAG_BYTE, 1), 'Rotation': (TAG_LIST, (TAG_FLOAT, [0.0 if side == 'south' else 180.0, 0.0])),
    }))


def build_cottage(rect, side, wall_h, look, rng):
    x0, z0, x1, z1, h = house('cottage', rect, side, wall_h, look)
    back = z0 + 1 if side == 'south' else z1 - 1
    bed = rng.choice(('red_bed', 'white_bed', 'blue_bed', 'yellow_bed'))
    put(x0 + 1, h + 1, back, bed, facing='west', part='head', occupied='false')
    put(x0 + 2, h + 1, back, bed, facing='west', part='foot', occupied='false')
    put(x1 - 1, h + 1, back, 'crafting_table')
    put(x1 - 1, h + 1, back + (1 if side == 'south' else -1), 'barrel', facing='up', open='false')
    put(x1 - 1, h + 2, back, 'lantern', hanging='false', waterlogged='false')
    put(x0 + 1, h + 1, (z0 + z1) // 2 + (1 if side == 'south' else -1), 'potted_poppy')
    # Flowers in front, either side of the door
    front = z1 + 1 if side == 'south' else z0 - 1
    for x in (x0, x1):
        put(x, h, front, 'grass_block', snowy='false')
        put(x, h + 1, front, rng.choice(FLOWERS))


def build_well():
    """A cobblestone well on the plaza, where the path from the pier crosses the lane."""
    cx, cz = CX, CZ + LANE_DZ
    h = round(smooth_ground(cx, cz))
    for x in range(cx - 2, cx + 3):
        for z in range(cz - 2, cz + 3):
            rim = abs(x - cx) == 2 or abs(z - cz) == 2
            put(x, h - 2, z, 'cobblestone')
            for y in (h - 1, h):
                put(x, y, z, 'cobblestone' if rim else 'water', **({} if rim else {'level': '0'}))
            put(x, h + 1, z, 'mossy_cobblestone' if rim and (x + z) % 3 == 0 else 'cobblestone' if rim else None)
            put(x, h + 4, z, 'cobblestone_slab', type='bottom', waterlogged='false')
    for x in (cx - 2, cx + 2):
        for z in (cz - 2, cz + 2):
            for y in (h + 2, h + 3):
                put(x, y, z, 'spruce_fence', north='false', south='false', east='false', west='false',
                    waterlogged='false')
    put(cx, h + 3, cz, 'lantern', hanging='true', waterlogged='false')


def build_farm(rng):
    """Crops in rows either side of a water channel, an oak log border, a composter and hay bales by it."""
    x0, z0, x1, z1 = abs_rect(FARM)
    h = round(smooth_ground((x0 + x1) // 2, (z0 + z1) // 2))
    xm = (x0 + x1) // 2
    crops = [('wheat', '7'), ('carrots', '7'), ('potatoes', '7'), ('beetroots', '3')]
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(0, h):
                put(x, y, z, 'dirt')
            if x in (x0, x1) or z in (z0, z1):
                put(x, h, z, 'oak_log', axis='x' if z in (z0, z1) else 'z')
            elif x == xm:
                put(x, h, z, 'water', level='0')
            else:
                crop, age = crops[(abs(x - xm) - 1 + (2 if x > xm else 0)) % len(crops)]
                put(x, h, z, 'farmland', moisture='7')
                put(x, h + 1, z, crop, age=age)
    put(x1 + 1, h + 1, z0, 'composter', level='3')
    put(x0 - 1, h + 1, z1, 'hay_block', axis='y')
    put(x0 - 1, h + 2, z1, 'hay_block', axis='x')
    put(x0 - 1, h + 1, z1 - 1, 'hay_block', axis='z')


def build_lane_lights():
    """Lamp posts along the lane, every six blocks on alternate sides."""
    for x in range(W):
        dx = x - CX
        if dx % 6 or abs(dx) <= PLAZA[2] + 1:
            continue
        z = CZ + LANE_DZ + (2 if (dx // 6) % 2 else -2)
        if to_shore(x, z) < BEACH_DRY + 1 or any(x0 <= x <= x1 and z0 <= z <= z1 for x0, z0, x1, z1, _ in village_pads()):
            continue
        h, _ = surface(x, z)
        put(x, h + 1, z, 'spruce_fence', north='false', south='false', east='false', west='false', waterlogged='false')
        put(x, h + 2, z, 'lantern', hanging='false', waterlogged='false')


def build_village():
    import random
    rng = random.Random(1996)
    looks = list(COTTAGE_LOOKS)
    for kind, rect, side, wall_h in HOUSES:
        if kind == 'centre':
            build_centre(rect, side, wall_h)
        elif kind == 'mart':
            build_mart(rect, side, wall_h)
        else:
            build_cottage(rect, side, wall_h, looks.pop(0), rng)
    build_well()
    build_farm(rng)
    build_lane_lights()


def check_village():
    """Every house and the farm, with two round them, must be on grass: clear of the beach and the stadium's wall."""
    bad = []
    for kind, r, *_ in HOUSES + [('farm', FARM)]:
        x0, z0, x1, z1 = abs_rect(r)
        cells = [(x, z) for x in range(x0 - 2, x1 + 3) for z in range(z0 - 2, z1 + 3)]
        beach = min(to_shore(x, z) for x, z in cells) - BEACH_DRY
        wall = min(ring(x, z) for x, z in cells) - WALL_RING
        if beach < 0 or wall < 1:
            bad.append(f'{kind} {r}: {beach:.1f} from the beach, {wall:.1f} from the wall')
    return bad


# --- NBT ---------------------------------------------------------------------------------------------------------

TAG_END, TAG_BYTE, TAG_INT, TAG_FLOAT, TAG_DOUBLE, TAG_STRING, TAG_LIST, TAG_COMPOUND = 0, 1, 3, 5, 6, 8, 9, 10


def w_str(out, s):
    b = s.encode('utf-8')
    out.write(struct.pack('>H', len(b)) + b)


def w_payload(out, tag, value):
    if tag == TAG_BYTE:
        out.write(struct.pack('>b', value))
    elif tag == TAG_INT:
        out.write(struct.pack('>i', value))
    elif tag == TAG_FLOAT:
        out.write(struct.pack('>f', value))
    elif tag == TAG_DOUBLE:
        out.write(struct.pack('>d', value))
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


# Everything above sits on a footing: one more layer, under the water's top layer, holding up whatever is above it.
# Sand and gravel fall, so a beach placed straight onto open water would drop to the sea bed before the server script
# could fill in under it (it did, the first time). The footing is sandstone under sand, log under the pier's posts
# and dirt under the rest; the server script fills in below it.
FOOTING = 1


def footing():
    feet = {}
    for (x, y, z), (name, props) in blocks.items():
        if y != 0 or not name:
            continue
        if name == 'minecraft:stripped_spruce_log':
            feet[(x, z)] = ('minecraft:stripped_spruce_log', {'axis': 'y'})
        elif name in ('minecraft:sand', 'minecraft:gravel'):
            feet[(x, z)] = ('minecraft:sandstone', {})
        elif name not in ('minecraft:spruce_planks', 'minecraft:spruce_fence'):
            feet[(x, z)] = ('minecraft:dirt', {})
    return feet


def write_nbt(path):
    """Positions not in `blocks` are structure void: placing the template leaves them alone. Written a layer up, on
    the footing."""
    assert all(0 <= x < W and y >= 0 and 0 <= z < L for x, y, z in blocks), 'a block is outside the template'
    placed = {(x, y + FOOTING, z): v for (x, y, z), v in blocks.items()}
    placed.update({(x, 0, z): v for (x, z), v in footing().items()})
    nbt_at = {(x, y + FOOTING, z): v for (x, y, z), v in block_nbt.items()}
    size = (W, max(y for _, y, _ in placed) + 1, L)
    palette, index, entries = [], {}, []
    for (x, y, z), (name, props) in sorted(placed.items(), key=lambda kv: (kv[0][1], kv[0][2], kv[0][0])):
        name = name or 'minecraft:air'
        key = (name, tuple(sorted(props.items())))
        if key not in index:
            index[key] = len(palette)
            pal = {'Name': (TAG_STRING, name)}
            if props:
                pal['Properties'] = (TAG_COMPOUND, {k: (TAG_STRING, str(v)) for k, v in sorted(props.items())})
            palette.append(pal)
        entry = {'state': (TAG_INT, index[key]), 'pos': (TAG_LIST, (TAG_INT, [x, y, z]))}
        if (x, y, z) in nbt_at:
            entry['nbt'] = (TAG_COMPOUND, nbt_at[(x, y, z)])
        entries.append(entry)
    root = {
        'DataVersion': (TAG_INT, DATA_VERSION),
        'size': (TAG_LIST, (TAG_INT, list(size))),
        'palette': (TAG_LIST, (TAG_COMPOUND, palette)),
        'blocks': (TAG_LIST, (TAG_COMPOUND, entries)),
        'entities': (TAG_LIST, (TAG_COMPOUND, [
            {'pos': (TAG_LIST, (TAG_DOUBLE, [x + 0.5, float(y + FOOTING), z + 0.5])),
             'blockPos': (TAG_LIST, (TAG_INT, [x, y + FOOTING, z])), 'nbt': (TAG_COMPOUND, nbt)} for (x, y, z), nbt in entities])),
    }
    buf = io.BytesIO()
    buf.write(struct.pack('>b', TAG_COMPOUND))
    w_str(buf, '')
    w_payload(buf, TAG_COMPOUND, root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gzip.compress(buf.getvalue(), mtime=0))
    return size


def build():
    build_island()
    build_bowl()
    anchors = [(cid, build_court(cid, dx, hw, hl, r)) for cid, dx, hw, hl, r in COURTS]
    build_field_edge()
    build_floodlights()
    build_big_ball()
    build_pier()
    build_village()
    build_path_lights()
    build_greenery()
    return anchors


def main():
    for problem in check_village():
        print('  !! village:', problem)
    anchors = build()
    size = write_nbt(OUT)
    solid = sum(1 for v in blocks.values() if v[0])
    print(f'wrote {OUT.relative_to(ROOT)}: {size[0]}x{size[1]}x{size[2]}, {solid} blocks')
    print('arena anchors relative to the placement corner (facing south):')
    for cid, (x, y, z) in anchors:
        print(f'  {cid}: +{x} +{y + FOOTING} +{z}')
    # The scripts that look after a placed stadium need its shape: keep the startup script's numbers in step
    tx, ty, tz = next(p for p, v in blocks.items() if v[0] == 'cobblemon_battle_tower:holo_battle_tower')
    ty += FOOTING
    want = {'STADIUM_MID_X': CX, 'STADIUM_MID_Z': CZ, 'STADIUM_SEMI_X': math.ceil(SHORE_MAX_N), 'STADIUM_W': W,
            'STADIUM_L': L, 'STADIUM_TERMINAL_X': tx, 'STADIUM_TERMINAL_Y': ty, 'STADIUM_TERMINAL_Z': tz}
    js_path = ROOT / 'kubejs/startup_scripts/campfiremons/battle_stadium.js'
    js = js_path.read_text()
    for name, value in want.items():
        js, n = re.subn(rf'\b{name} = \d+', f'{name} = {value}', js)
        assert n == 1, f'{name} not found in {js_path.name}'
    js = re.sub(r'STADIUM_SEMI_Z = \d+ \*', f'STADIUM_SEMI_Z = {want["STADIUM_SEMI_X"]} *', js)
    if js != js_path.read_text():
        js_path.write_text(js)
        print(f'updated the stadium\'s shape in {js_path.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
