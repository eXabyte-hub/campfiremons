#!/usr/bin/env python3
"""Adds the Unbound chapter to the live book, in place [asked for on 2026-12-12].

Season 2: RCT's Unbound league as a harder post-game series (tools/gen_unbound.py; DESIGN.md, the Unbound row). A hub
that says how it works (finish Radical Red, /series unbound once it opens, a fresh run from level 19, hard on purpose),
a quest on building a team for it, then every fight in order, one quest per fight, completed by
campfiremons:unbound/<fight> (gen_unbound.py writes those advancements). The 30 key fights snake down three rows so
each link is short: the Elite Four as a block of four, the Champion and the last fight as gears. The 18 optional
fights sit beside the fight they follow, and the post-Champion ones (title defenses, the Battleground, Trainer Blue)
in their own row. The hub depends on the Hall of Fame's "Champion!" quest. Names, levels, format, aces and biomes come
from the trainer files gen_unbound.py wrote. Last in the Gym Challenge group. Safe to re-run: it does nothing once
the chapter exists.
    python3 tools/quest_book/add_unbound.py [--replace: rebuild it, only before it's released]
"""
import sys
from pathlib import Path

import new_chapter as nc

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gen_unbound  # noqa: E402

bb = nc.bb
GYMS = '33ACE78A3A205CA0'
CHAMPION_QUEST = '534ACB982620E7AD'   # stage_9.snbt "Champion!" (campfiremons:stage/9)
INITIAL_CAP = 15                      # defaultconfigs/rctmod-server.toml initialLevelCap

X0, STEP = 3.2, 1.5                   # the first column, and the gap between columns
ROWS = [-4.4, -1.6, 1.6, 5.2]         # three rows of key fights, then the post-Champion row
PER_ROW = 10

# RCT's biome tags (NeoForge's c: tags and vanilla's has_structure ones) as players would say them
BIOMES = {
    'is_plains': 'plains', 'is_sparse_vegetation': 'sparse grassland', 'is_rare': 'rare biomes',
    'has_structure/end_city': 'the End\'s outer islands', 'is_forest': 'forests',
    'is_dense_vegetation': 'dense forest', 'is_swamp': 'swamps', 'is_nether': 'the Nether',
    'is_badlands': 'badlands', 'is_wasteland': 'wastelands', 'is_savanna': 'savannas',
    'has_structure/ancient_city': 'the Deep Dark', 'is_hill': 'hills', 'is_mountain': 'mountains',
    'is_peak': 'peaks', 'has_structure/desert_pyramid': 'deserts', 'has_structure/jungle_temple': 'jungles',
    'has_structure/nether_fortress': 'the Nether', 'is_wet': 'wet biomes', 'is_water': 'water',
    'is_river': 'rivers', 'is_beach': 'beaches', 'is_jungle': 'jungles', 'is_spooky': 'spooky biomes',
    'is_underground': 'cave biomes underground',
}
# A whitelisted tag the trainer's own blacklist rules out (RCT checks the blacklist first)
RULED_OUT = {'is_end': {'has_structure/end_city'}, 'is_nether': {'is_nether', 'has_structure/nether_fortress'},
             'is_underground': {'is_underground', 'has_structure/ancient_city'}, 'is_water': {'is_water'}}
SPECIES = {'tapufini': 'Tapu Fini', 'porygonz': 'Porygon-Z'}


def species_name(s):
    return SPECIES.get(s, s.capitalize())


def join(words, last='or'):
    return words[0] if len(words) == 1 else ', '.join(words[:-1]) + f' {last} ' + words[-1]


def where(mob):
    out = set()
    for tag in mob.get('biomeTagBlacklist', []):
        out |= RULED_OUT.get(tag, set())
    names = []
    for tag in mob.get('biomeTagWhitelist', []):
        name = BIOMES[tag]                    # KeyError: a tag this table doesn't know yet
        if tag not in out and name not in names:
            names.append(name)
    return names


def texts(steps):
    key = [st for st in steps if not st['optional']]
    extra = len(steps) - len(key)
    cap = max(INITIAL_CAP, key[0]['level'])
    doubles = sum(st['doubles'] for st in key)
    hub = ('Unbound', 'Season 2: a harder league', [
        'A third journey for Champions: the &eUnbound&r league. Rival Wayne, 8 gym leaders, Team Shadow and the Light '
        f'of Ruin, an Elite Four and Champion Jax: {len(key)} fights from level {key[0]["level"]} to '
        f'{key[-1]["level"]}, and {extra} more for anyone who wants them.',
        '',
        'It is the hardest league here. Every Pokémon you face has perfect IVs and a full EV spread, most teams Mega '
        'Evolve, and every trainer uses the &eRun \\& Bun AI&r: they play like a strong human player (the Run \\& Bun '
        'chapter says how). You can use 2 items from your bag in each fight.',
        '',
        '&eStarting:&r type &e/series unbound&r. It opens for everyone at the same moment, so you all start together; '
        f'&e/series&r says when. It\'s a fresh run: your level cap starts at {cap} and rises with each fight you win, '
        'so raise a new team for it. Trainers won\'t battle a team above your cap, and Pokémon above it gain no EXP.',
        '',
        'Switching never loses progress: your stage and everything it unlocked, your quests, Radical Red and every '
        'other series carry on where you left them. &e/series freeroam&r brings your main team back for a while.',
        '',
        'The fights turn up in the wild, one at a time and in order, with a chat message when yours arrives. Each '
        'quest below says where. Gym, Elite Four and Champion wins are announced in chat and on Discord.',
    ])
    team = ('A Team for Unbound', f'Start again at level {cap}', [
        f'Your Radical Red team is far above Unbound\'s level cap, so this run needs new Pokémon: the cap starts at '
        f'{cap}, and trainers won\'t battle a team above it.',
        '',
        'The trainers bring perfect IVs, full EVs, the right natures and good held items. Meet them on level terms:',
        '',
        '- Breed or catch Pokémon you haven\'t used yet. Eggs hatch at level 1, well under the cap.',
        '- Train their EVs and fix their IVs and natures before the first fight: the &eTraining&r chapter covers '
        'candy, vitamins, mints and Bottle Caps.',
        f'- Give every Pokémon a held item, and plan for double battles: {doubles} of the {len(key)} fights are.',
        '- Expect hazards, setup moves, Focus Sashes and smart switching. Scout the team in each quest and bring '
        'answers.',
    ])
    return hub, team


def ftb(text):
    """FTB reads & as a formatting code, so a name's own & ("Shadow Admin Marlon & Grunt") is written \\&."""
    return text.replace('&', '\\&')


def named(st, steps):
    """A fight's name for "once you've beaten ...": with its level when the name is used more than once."""
    same = [s for s in steps if s['name'] == st['name']]
    return ftb(st['name'] if len(same) == 1 else f'{st["name"]} (Lv {st["level"]})')


def fight_text(st, steps):
    by_slug = {s['slug']: s for s in steps}
    sizes = sorted({len(t) for t in st['teams']})
    levels = [p['level'] for t in st['teams'] for p in t]
    aces = []
    for t in st['teams']:
        name = species_name(gen_unbound.ace(t)['species'])
        if name not in aces:
            aces.append(name)
    lv = f'Lv {min(levels)}' if min(levels) == max(levels) else f'Lv {min(levels)} to {max(levels)}'
    fmt = 'double battle' if st['doubles'] else 'single battle'
    desc = [f'{join([str(n) for n in sizes])} Pokémon, {lv}, a {fmt}. Ace: {join(aces)}.']
    if len(st['ids']) > 1:
        desc += ['', f'There are {len(st["ids"])} versions of this team, and you meet one of them.']
    if not st['optional']:
        desc += ['', f'While this is your next fight, your level cap is {max(INITIAL_CAP, st["level"])}.']
    after = [by_slug[s] for s in st['after']]
    if len(after) > 1:
        kinds = {a['type'] for a in after}
        once = ('the whole Elite Four' if kinds == {'e4'} else f'all {len(after)} title defenses' if kinds == {'champ'}
                else f'all {len(after)} Battleground fights')
        assert kinds in ({'e4'}, {'champ'}, {'battleground'}), kinds
    else:
        once = named(after[0], steps) if after else None
    places = where(st['mob'])
    desc += ['', 'Turns up in ' + join(places) + (f', once you\'ve beaten {once}.' if once else '.')]
    if st['optional']:
        desc += ['', 'Optional: it doesn\'t raise your level cap, and the fights after it don\'t wait for it.']
    return desc


def positions(steps):
    """{slug: (x, y)}: the key fights snake down three rows, the optional ones sit by the fight they follow."""
    key = [st for st in steps if not st['optional']]
    e4 = [st for st in key if st['type'] == 'e4']
    line = [st for st in key if st['type'] != 'e4']
    first_e4 = key.index(e4[0])
    assert key[first_e4:first_e4 + 4] == e4 and len(key) == first_e4 + 6, 'the Elite Four, the Champion, one last fight'
    pos = {}
    for i, st in enumerate(key[:first_e4]):
        row, col = divmod(i, PER_ROW)
        pos[st['slug']] = (X0 + (col if row % 2 == 0 else PER_ROW - 1 - col) * STEP, ROWS[row])
    row = (first_e4 - 1) // PER_ROW
    assert row == 2 and (first_e4 - 1) % PER_ROW <= 3, 'the third row has room for the Elite Four block'
    col = (first_e4 - 1) % PER_ROW + 1
    for i, st in enumerate(e4):
        pos[st['slug']] = (X0 + (col + i // 2) * STEP, ROWS[2] + (-0.75 if i % 2 == 0 else 0.75))
    pos[key[-2]['slug']] = (X0 + (col + 2.4) * STEP, ROWS[2])
    pos[key[-1]['slug']] = (X0 + (col + 3.9) * STEP, ROWS[2])
    blocks = {'title_defense': (8, -1), 'battleground': (4.5, -1), 'trainer': (0, 0)}   # first column, direction
    counts = {}
    for st in steps:
        if not st['optional']:
            continue
        block = next((b for b in blocks if st['slug'].startswith(b + '_')), None)
        if block:
            i = counts.get(block, 0)
            counts[block] = i + 1
            start, direction = blocks[block]
            pos[st['slug']] = (X0 + (start + direction * (i // 2)) * STEP, ROWS[3] + (-0.75 if i % 2 == 0 else 0.75))
        elif st['after']:
            x, y = pos[st['after'][0]]
            pos[st['slug']] = (x, y - 1.3)    # above the fight it follows (both are in the first row)
            assert y == ROWS[0], st['slug']
        else:
            pos[st['slug']] = (X0, ROWS[0] - 1.3)   # Wayne's first, optional fight: above his first key fight
    assert len(set(pos.values())) == len(steps), 'two fights in one place'
    return pos


def main():
    steps = gen_unbound.steps()
    key = [st for st in steps if not st['optional']]
    champion = key[-2]
    assert champion['type'] == 'champ', champion['slug']
    ch = nc.NewChapter('unbound', GYMS, 'Unbound', bb.poke_icon(gen_unbound.ace(champion['team'])['species']))
    if ch.path.exists() and '--replace' in sys.argv:
        ch.remove()   # only before it's released: new IDs reset progress on its quests
    if ch.path.exists():
        print('The Unbound chapter is already in the book')
        return
    hub_text, team_text = texts(steps)
    # The hub completes itself with Radical Red's last stage, as the Run & Bun hub does (add_run_and_bun.py says why)
    hub = ch.quest(0, 0, 'rctmod:trainer_card', [{'advancement': 'campfiremons:stage/9', 'criterion': '',
                                                  'id': bb.new_id(), 'type': 'advancement'}], [bb.r_xp(3)], *hub_text,
                   shape='gear', size=2.5, deps=[CHAMPION_QUEST])
    ch.quest(-3.2, 0, 'cobblemon:destiny_knot', [bb.t_check()], [bb.r_xp(1)], *team_text, shape='rsquare',
             deps=[hub], hide_lines=True, optional=True)

    pos = positions(steps)
    quests = {}
    for st in steps:
        x, y = pos[st['slug']]
        last = st is key[-1]
        big = st is champion or last
        leader = st['type'] == 'leader' and not st['optional']
        e4 = st['type'] == 'e4'
        rewards = [bb.r_xp(10 if big else 5 if e4 else 4 if leader else 3)]
        if big:
            rewards.append(nc.dollars(5000))
        elif e4:
            rewards.append(nc.dollars(1500))
        elif leader:
            rewards.append(nc.dollars(1000))
        if st['optional']:
            shape, size = ('gear', 1.3) if st['slug'].startswith('trainer_') else ('rsquare', 1.0)
        else:
            shape, size = ('gear', 1.6) if big else ('octagon', 1.3) if leader else ('octagon', 1.2) if e4 \
                else ('hexagon', 1.0)
        deps = [quests[s] for s in st['after']] or [hub]
        sub = f'Optional · Lv {st["level"]}' if st['optional'] else f'Unbound · Lv {max(INITIAL_CAP, st["level"])}'
        quests[st['slug']] = ch.quest(
            x, y, bb.poke_icon(gen_unbound.ace(st['team'])['species']),
            [{'advancement': f'campfiremons:unbound/{st["slug"]}', 'criterion': '', 'id': bb.new_id(),
              'type': 'advancement'}], rewards, ftb(st['name']), sub, fight_text(st, steps), shape=shape, size=size,
            deps=deps, optional=st['optional'], hide_lines=len(deps) > 4)   # the Battleground and Blue: 6 and 7 links
    ch.banner('unbound', -1.4, -2.5, 1.2)                    # above the hub, clear of the lines to the first fights
    ch.banner('unbound_postgame', X0 + 2.5 * STEP, ROWS[3] - 1.8, 0.6)
    cid = ch.write(ch.next_order_index())
    print(f'Added the Unbound chapter {cid}: {len(ch.quests)} quests ({len(key)} key fights, '
          f'{len(steps) - len(key)} optional)')


if __name__ == '__main__':
    main()
