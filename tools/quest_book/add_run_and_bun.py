#!/usr/bin/env python3
"""Adds the Run & Bun chapter to the live book, in place [asked for on 2026-12-04].

The post-game Space and Apocalypse series (tools/import_astro_trainers.py; DESIGN.md, the Run & Bun row): a hub that
says how they work (finish Radical Red, an admin starts you on one, a fresh run with its own level cap, stages and
unlocks kept), a quest on the Run & Bun AI and one on freeroam, then each series' fights in order, one quest per fight,
completed by campfiremons:runbun/<trainer> (the import writes those advancements, RCT's defeat_count trigger like the
stage ones). The hub depends on the Hall of Fame's "Champion!" quest. Names, levels, format, ace and biomes come from
the imported trainer files. Last in the Gym Challenge group. Safe to re-run: it does nothing once the chapter exists.
    python3 tools/quest_book/add_run_and_bun.py [--replace: rebuild it, only before it's released]
"""
import json
import sys
from pathlib import Path

import new_chapter as nc

bb = nc.bb
ROOT = Path(__file__).resolve().parents[2]
RCT = ROOT / 'kubejs/data/rctmod'
GYMS = '33ACE78A3A205CA0'
CHAMPION_QUEST = '534ACB982620E7AD'   # stage_9.snbt "Champion!" (campfiremons:stage/9)
INITIAL_CAP = 15                      # defaultconfigs/rctmod-server.toml initialLevelCap

BIOMES = {
    'is_temperate': 'temperate biomes', 'is_hills': 'hills', 'is_floral': 'flower fields', 'is_savanna': 'savannas',
    'is_tropical_island': 'tropical islands', 'is_coast': 'coasts', 'is_freshwater': 'lakes and rivers',
    'is_grassland': 'grasslands', 'is_beach': 'beaches', 'is_forest': 'forests', 'is_swamp': 'swamps',
    'is_jungle': 'jungles', 'is_desert': 'deserts', 'is_badlands': 'badlands', 'is_mushroom': 'mushroom fields',
    'is_warm_ocean': 'warm oceans', 'is_highlands': 'highlands', 'is_mountain': 'mountains', 'is_basalt': 'basalt deltas',
    'is_volcanic': 'volcanic biomes', 'is_spooky': 'spooky biomes', 'is_nether_desert': 'Nether deserts',
    'is_dense': 'dense forests', 'is_deep_dark': 'the Deep Dark', 'is_nether': 'the Nether', 'is_island': 'islands',
    'is_magical': 'magical biomes', 'is_dripstone': 'dripstone caves', 'is_lush': 'lush caves', 'is_cave': 'caves',
    'is_plateau': 'plateaus', 'is_peak': 'peaks', 'is_snowy_forest': 'snowy forests', 'is_taiga': 'taigas',
    'is_tundra': 'tundras', 'is_plains': 'plains', 'is_lukewarm_ocean': 'lukewarm oceans',
}
SERIES = [('space', 'Space', 'space_series'), ('apocalypse', 'Apocalypse', 'apocalypse_series')]

HUB = ('Run \\& Bun', 'Post-game: two new journeys', [
    'Finished Radical Red? Two harder journeys wait: &eSpace&r, from Brock to Champion Astro, and &eApocalypse&r, from '
    'Falkner to Champions Red and Greta. Gym leaders, an Elite Four and a Champion each, levels 13 to 100.',
    '',
    'Their trainers have competitive teams, some fight double battles, and all of them use the &eRun \\& Bun AI&r: '
    'they play like a strong human player. As in Radical Red\'s gyms, you can use 2 items from your bag in each fight.',
    '',
    '&eStarting one:&r type &e/series space&r or &e/series apocalypse&r. It\'s a fresh run: your level cap starts again '
    f'at {INITIAL_CAP} and rises with each fight you win, so build a new team. Trainers won\'t battle a team above your '
    'cap, and Pokémon above it gain no EXP.',
    '',
    'Switching never loses progress: your stage and everything it unlocked, your quests, Radical Red, and each series '
    'carry on where you left them. &e/series&r on its own shows where you are.',
    '',
    'The fights turn up in the wild like key fights: one at a time, in order, each once you\'ve beaten the one before. '
    'Each quest below says where. Ones you\'ve beaten can come back for a rematch, without the chat alert.',
])
AI = ('The Run \\& Bun AI', 'How they battle', [
    'Based on the Pokémon Run \\& Bun romhack\'s battle AI:',
    '',
    '- It scores every move and switch on damage, type matchups and speed, and goes for one-hit and two-hit KOs.',
    '- It switches out of bad matchups, into faster counters and safe pivots.',
    '- It keeps track of Stealth Rock, Spikes, weather and Trick Room, and sets up Tailwind or Trick Room itself.',
    '- It Mega Evolves straight away and makes full use of held items. No Z-Moves, Dynamax or Terastallizing.',
    '',
    'Expect hazards, setup, focus sashes and smart switching. Scout teams, bring answers, and don\'t be afraid to switch.',
])
FREEROAM = ('A Break From the Run', 'Your main team again', [
    'Want your old team back for a while? Type &e/series freeroam&r: no level cap steps (it\'s 100), so your main team '
    'can battle anyone. Your Space and Apocalypse progress is kept: &e/series space&r or &e/series apocalypse&r carries '
    'on where you left off, and &e/series radicalred&r takes you back to Radical Red.',
])


def fights(series):
    """The series' fights in order: [(id, trainer, mob)], following each one's requiredDefeats."""
    found = {}
    for f in sorted((RCT / 'mobs/trainers/single').glob(f'{series}_*.json')):
        found[f.stem] = (json.loads((RCT / 'trainers' / f.name).read_text()), json.loads(f.read_text()))
    order, done = [], set()
    while len(order) < len(found):
        ready = sorted(t for t, (_, m) in found.items() if t not in done
                       and all(set(req) <= done for req in m['requiredDefeats']))
        assert ready, f'{series}: requiredDefeats loop'
        for t in ready:
            order.append((t,) + found[t])
            done.add(t)
    return order


def species_name(s):
    return {'hooh': 'Ho-Oh', 'kommoo': 'Kommo-o', 'porygon2': 'Porygon2', 'tapufini': 'Tapu Fini',
            'ironbundle': 'Iron Bundle', 'ironhands': 'Iron Hands', 'ironmoth': 'Iron Moth', 'greattusk': 'Great Tusk',
            'ragingbolt': 'Raging Bolt', 'walkingwake': 'Walking Wake', 'fluttermane': 'Flutter Mane',
            'mimikyu': 'Mimikyu'}.get(s, s.capitalize())


def title_of(name, is_champ, is_e4):
    """'Brock', 'Elite Four Steven', 'Champion Astro' from the data pack's mixed names (the row says the series)."""
    for w in ('Apocalypse ', 'Space ', 'Elite 4 ', 'Champion '):
        name = name.replace(w, '')
    name = name.replace('Astro-Champion', 'Astro').strip()
    return f'Champion {name}' if is_champ else f'Elite Four {name}' if is_e4 else name


def fight_text(trainer, mob, prev_name):
    team = trainer['team']
    levels = [p['level'] for p in team]
    ace = max(enumerate(team), key=lambda ip: (ip[1]['level'], ip[0]))[1]   # the last of the highest level
    cap = max(INITIAL_CAP, max(levels))
    fmt = 'double battle' if 'DOUBLES' in trainer.get('battleFormat', '') else 'single battle'
    where = [BIOMES.get(t, t.replace('is_', '').replace('_', ' ')) for t in mob.get('biomeTagWhitelist', [])]
    lv = f'Lv {min(levels)}' if min(levels) == max(levels) else f'Lv {min(levels)} to {max(levels)}'
    desc = [f'{len(team)} Pokémon, {lv}, a {fmt}. Ace: {species_name(ace["species"])}.',
            '',
            f'While this is your next fight, your level cap is {cap}.',
            '',
            ('Turns up ' + ('anywhere in the overworld' if not where else 'in ' + ', '.join(where[:-1])
                            + (' or ' if len(where) > 1 else '') + where[-1]))
            + (f', once you\'ve beaten {prev_name}.' if prev_name else '.')]
    return desc, ace, cap


def main():
    ch = nc.NewChapter('run_and_bun', GYMS, 'Run \\& Bun', 'rctmod:trainer_card')
    if ch.path.exists() and '--replace' in sys.argv:
        ch.remove()   # only before it's released: new IDs reset progress on its quests
    if ch.path.exists():
        print('The Run & Bun chapter is already in the book')
        return
    # The hub completes itself with Radical Red's last stage (the advancement the "Champion!" quest uses): as a tick box,
    # a player who never ticked it had every fight quest locked, and a fight won meanwhile never completed its quest
    # [fixed 2026-12-06]. In the live book its task kept the tick box's id, so players who ticked it keep it.
    hub = ch.quest(0, 0, 'rctmod:trainer_card', [{'advancement': 'campfiremons:stage/9', 'criterion': '', 'id': bb.new_id(),
                                                  'type': 'advancement'}], [bb.r_xp(3)], *HUB, shape='gear', size=2.5,
                   deps=[CHAMPION_QUEST])
    ch.quest(-3.2, -1.4, bb.poke_icon('porygon2'), [bb.t_check()], [bb.r_xp(1)], *AI, shape='rsquare', deps=[hub],
             hide_lines=True, optional=True)
    ch.quest(-3.2, 1.4, 'minecraft:compass', [bb.t_check()], [bb.r_xp(1)], *FREEROAM, shape='rsquare', deps=[hub],
             hide_lines=True, optional=True)

    x0, step = 3.2, 1.7
    for row, (series, label, art) in enumerate(SERIES):
        y = -2.6 if row == 0 else 2.6
        prev_qid, prev_name, prev_y = hub, None, y
        order = fights(series)
        col = 0
        champions = [t for t, tr, m in order if 'champion' in t or 'greta' in t]
        for t, trainer, mob in order:
            desc, ace, cap = fight_text(trainer, mob, prev_name)
            is_champ = t in champions
            # The data pack's Elite Four: Space names them "Elite 4 ...", Apocalypse's are its four fights from Lv 72
            is_e4 = 'Elite 4' in trainer['name'] or (not is_champ and cap >= 72)
            title = title_of(trainer['name'], is_champ, is_e4)
            desc, ace, cap = fight_text(trainer, mob, prev_name)
            if is_champ and len(champions) > 1:
                # Apocalypse ends with two Champions, both after the same fight: side by side, one above the other
                i = champions.index(t)
                x, qy = x0 + col * step, y + (-0.9 if i == 0 else 0.9)
            else:
                x, qy = x0 + col * step, y
                col += 1
            rewards = [bb.r_xp(10 if is_champ else 5 if is_e4 else 3)]
            if is_champ:
                rewards.append(nc.dollars(5000))
            elif is_e4:
                rewards.append(nc.dollars(1500))
            qid = ch.quest(x, qy, bb.poke_icon(ace['species']),
                           [{'advancement': f'campfiremons:runbun/{t}', 'criterion': '', 'id': bb.new_id(),
                             'type': 'advancement'}], rewards, title, f'{label} · Lv {cap}', desc,
                           shape='gear' if is_champ else 'hexagon', size=1.6 if is_champ else 1.1, deps=[prev_qid])
            if not (is_champ and len(champions) > 1):
                prev_qid, prev_name = qid, title
        ch.banner(art, x0 + (col - 1) * step / 2 + 0.6, y - 1.35 if row == 0 else y + 1.5, 0.7)
    ch.banner('run_and_bun', -1.2, -3.2, 1.2)   # left of Space's first fight
    cid = ch.write(ch.next_order_index())
    print(f'Added the Run & Bun chapter {cid}: {len(ch.quests)} quests')


if __name__ == '__main__':
    main()
