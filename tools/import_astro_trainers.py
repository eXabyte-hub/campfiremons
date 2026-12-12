#!/usr/bin/env python3
"""The Run & Bun trainer fights (asked for on 2026-12-04): 26 gym, Elite Four and Champion fights in two series of their
own, Space and Apocalypse, from JHooten's "Cobblemon: Run & Bun Trainer DP" (Modrinth astro-mons-trainer-dp, MIT), with
the trainer skins from his "Astro-Mons ResourcePack" (Modrinth astro-mons-resourcepack, MIT). Their battles use the Run &
Bun AI (`"ai": {"type": "rb"}`), from the Cobblemon: Run & Bun (Advanced Trainer AI) mod.

Brought into kubejs/ rather than shipped as the data pack, because the data pack also carries things we don't want
(Open Loader packs rank above KubeJS data, so they couldn't be overridden):
- `example`, a test trainer (Terapagos 58, Landorus 50) with no series and `optional: false`. RCT counts a non-optional
  trainer whose series matches towards the level cap, and an empty series matches every series, so it would have
  become a level-cap step for everyone on Radical Red.
- 43 copies of RCT's own files: 39 identical, and 4 that change every RCT trainer: legendary/pokeballs and
  legendary/archeology without RCT's "level 50+, first defeat" conditions (Ancient Origin, Beast and Dream Balls and
  fossils from any trainer), generic/common with archaeology for fishing, and the swimmer group at twice the spawn
  weight in other biomes.
- Spawn groups (galaxy, lumy, mod, team_rocket_*) and their loot tables, for trainers the data pack doesn't have.
And from the resource pack, only the 26 fights' skins: it also replaces RCT's default trainer skin (every RCT trainer
without one of its own) and the Trainer Card's icon, and adds dialogue lines for trainers we don't have.

Kept as the data pack has them [decided 2026-12-04]: Space and Apocalypse are their own series, so their fights only
spawn for a player in that series (RCT's spawner and level cap follow the player's current series). Everyone starts
in Radical Red (rctmod-server.toml initialSeries) and only an op can move a player: `/rctmod player set series space
<player>`. Their level cap then follows that chain. Any op can also summon one: `/rctmod trainer summon space_brock`.

    python3 -I tools/import_astro_trainers.py
Reads the zips in tools/vendor/ (the files as downloaded, not shipped). To update, put the new zips there, change the
names below, and re-run. It rewrites only the space_*/apocalypse_* files and the series, type and licence files.
"""
import json
import os
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_ZIP = ROOT / 'tools/vendor/AstroTrainersDP-2.1.zip'
SKINS_ZIP = ROOT / 'tools/vendor/RBSkins-1.0-beta.zip'
DATA_OUT = ROOT / 'kubejs/data/rctmod'
ASSETS_OUT = ROOT / 'kubejs/assets/rctmod'

FIGHT = re.compile(r'^(space|apocalypse)_[a-z0-9_]+$')
SERIES = ('space', 'apocalypse')

# Fixes to the teams [found 2026-12-04, checked against Cobblemon 1.8.4, Mega Showdown 1.3.3 and the RCT API source].
# RCT API's PokemonModel reads forms only from `aspects` (a list); the data pack also writes `aspect` and `form`, which
# it ignores, so those Pokémon came out in their ordinary form. Its held items are registry ids, and three of the data
# pack's don't exist (the Pokémon then holds nothing: no Primal Kyogre, no Mega Manectric). One move is misspelt.
FORM_ASPECTS = {'hisuian': 'hisuian', 'female': 'female', 'attack': 'attack-forme', 'therian-forme': 'therian-forme',
                'sky-forme': 'sky-forme'}
ITEMS = {'mega_showdown:blueorb': 'mega_showdown:blue_orb', 'mega_showdown:souldew': 'mega_showdown:soul_dew',
         'mega_showdown:manectrite': 'mega_showdown:manectite'}
# A bare item id is read as cobblemon:, and these are Mega Showdown's (RCT API then refuses the Pokémon: "invalid held
# item 'cobblemon:booster_energy'", found building every team on a scratch server)
ITEMS.update({i: 'mega_showdown:' + i for i in ('booster_energy', 'cornerstone_mask', 'chill_drive', 'lustrous_orb',
                                               'soul_dew')})
MOVES = {'scaleshoot': 'scaleshot'}
NAMES = {'Elite 4 Pheobe': 'Elite 4 Phoebe'}   # the trainer's name as players see it (the id stays space_pheobe)
# Pokémon the data pack gives no EVs (`"evs": {}`), unlike every other one in both series [found 2026-12-06]: the usual
# spread for each one's nature, item and moves
EVS = {
    'space_misty': {'politoed': {'hp': 252, 'spa': 252, 'spd': 4},     # Modest, Drizzle, Eject Button: bulky rain setter
                    'ludicolo': {'hp': 4, 'spa': 252, 'spe': 252},     # Modest, Swift Swim, Life Orb
                    'starmie': {'spa': 252, 'spd': 4, 'spe': 252},     # Timid, Choice Specs
                    'crawdaunt': {'hp': 4, 'atk': 252, 'spe': 252}},   # Adamant, Dragon Dance, Focus Sash
    'space_janine': {'scolipede': {'hp': 4, 'atk': 252, 'spe': 252}},  # Naive, Speed Boost, Swords Dance
}
# Item use in battle, as Radical Red's gyms, Elite Four and Champion have it (39 of its 48 series fights; the rest are
# rival fights) [decided 2026-12-06: the data pack sets no limit, so a player could heal without end]. RCT API's
# BattleRules: each side may use 2 bag items (potions, revives) per battle; these trainers carry none.
BATTLE_RULES = {'maxItemUses': 2}
# No Terastallizing [decided 2026-12-12, with Season 2]. The data pack turns it on for 20 of the 27 fights
# (`ai.data.canTera`, some with a `teraTarget`) and gives their Pokémon Tera types (`gimmicks.tera`), and it broke
# battles: on 2026-12-06 five of six fights where the AI Terastallized stopped (a spread move refused with "You can't
# choose a target", or no further AI turn), and only a relog ended them. Left on then, off now: the Run & Bun AI's
# own default is no Tera, and without `gimmicks.tera` RCT's AI (Olympia and Grimsley, the two double battles the data
# pack leaves on it) has nothing to Terastallize either. Mega Evolution is unaffected.
TERA_KEYS = ('canTera', 'teraTarget')


# Post-game series [decided 2026-12-04: "a post Radical Red series"]. Every fight, and both series, require Radical Red
# completed (RCT's completed-series record, kept when a player switches). RCT checks a trainer's requiredSeries in
# canBattle, so a fight refuses a player who hasn't finished Radical Red even when it's summoned, and never spawns for
# them. Switching series clears RCT's record of beaten trainers (not the completed series, stages, quests or unlocks), so
# before the Champion a switch would throw away a player's Radical Red run; afterwards it's a fresh run with a new team.
REQUIRED_SERIES = [['radicalred']]


def fix_team(trainer, fight):
    """Applies the fixes above in place; returns what it changed (the item rule and no Tera aren't listed: every
    fight gets them)."""
    changes = []
    trainer['battleRules'] = dict(BATTLE_RULES)
    ai = trainer.get('ai', {})
    if any(k in ai.get('data', {}) for k in TERA_KEYS):
        ai['data'] = {k: v for k, v in ai['data'].items() if k not in TERA_KEYS}
        if not ai['data']:
            del ai['data']
    for p in trainer['team']:
        gimmicks = {k: v for k, v in p.get('gimmicks', {}).items() if k not in ('tera', 'teraType')}
        if gimmicks:
            p['gimmicks'] = gimmicks
        else:
            p.pop('gimmicks', None)
    for p in trainer['team']:
        evs = EVS.get(fight, {}).get(p['species'])
        if evs and not p.get('evs'):
            p['evs'] = dict(evs)
            changes.append(f"{p['species']} EVs none -> " + ' / '.join(f'{v} {k}' for k, v in evs.items()))
    if trainer.get('name') in NAMES:
        changes.append(f"name {trainer['name']} -> {NAMES[trainer['name']]}")
        trainer['name'] = NAMES[trainer['name']]
    for p in trainer['team']:
        for key in ('form', 'aspect'):
            if key in p:
                value = p.pop(key)
                aspect = FORM_ASPECTS[value]           # KeyError: a form this table doesn't know yet
                p['aspects'] = sorted(set(p.get('aspects', [])) | {aspect})
                changes.append(f"{p['species']} {key} {value} -> aspects {aspect}")
        item = p.get('heldItem')
        if isinstance(item, str) and item in ITEMS:
            p['heldItem'] = ITEMS[item]
            changes.append(f"{p['species']} item {item} -> {ITEMS[item]}")
        for m in [m for m in p.get('moveset', []) if m in MOVES]:
            p['moveset'] = [MOVES[m] if x == m else x for x in p['moveset']]
            changes.append(f"{p['species']} move {m} -> {MOVES[m]}")
    return changes

LICENSE = """The space_* and apocalypse_* trainers (trainers/, mobs/trainers/single/), series/space.json,
series/apocalypse.json and trainer_types/space.json are from "Cobblemon: Run & Bun Trainer DP" 2.1 by JHooten
(https://modrinth.com/datapack/astro-mons-trainer-dp), and their skins (assets/rctmod/textures/trainers/single/) from
"Astro-Mons ResourcePack" 1.0-beta by JHooten (https://modrinth.com/resourcepack/astro-mons-resourcepack). Both are
released under the MIT License:

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

The files the data pack also carries that aren't here, and why, are listed in tools/import_astro_trainers.py, which
writes these. Everything else is as the packs ship it, apart from the fixes below.
"""


def stem(name):
    return Path(name).stem


FIGHTS_JS = ROOT / 'kubejs/server_scripts/campfiremons/run_and_bun_fights.js'


def fight_title(name, label, is_champ, is_e4):
    """'Space Brock', 'Space Elite Four Steven', 'Apocalypse Champion Red': the data pack's names are mixed ('Elite 4
    Steven', 'Astro-Champion', 'Apocalypse Falkner'), and a bare 'Brock' would read as Radical Red's."""
    for w in ('Apocalypse ', 'Space ', 'Elite 4 ', 'Champion '):
        name = name.replace(w, '')
    name = name.replace('Astro-Champion', 'Astro').strip()
    return f'{label} ' + (f'Champion {name}' if is_champ else f'Elite Four {name}' if is_e4 else name)


def write_fight_list():
    """run_and_bun_fights.js: every Space and Apocalypse fight in chain order, for key_fight_alerts.js. Unlike Radical
    Red's gym leaders, Elite Four and Champion, which wait in their gyms, all of these roam the wild, so all are listed."""
    groups = []
    for series, label in (('space', 'Space'), ('apocalypse', 'Apocalypse')):
        found = {}
        for f in sorted((DATA_OUT / 'mobs/trainers/single').glob(f'{series}_*.json')):
            found[f.stem] = (json.loads((DATA_OUT / 'trainers' / f.name).read_text()), json.loads(f.read_text()))
        champions = [t for t in found if 'champion' in t or t == 'apocalypse_greta']
        done, order = set(), []
        while len(order) < len(found):
            ready = sorted(t for t, (_, m) in found.items() if t not in done
                           and all(set(req) <= done for req in m['requiredDefeats']))
            assert ready, f'{series}: requiredDefeats loop'
            order += ready
            done |= set(ready)
        for t in order:
            trainer = found[t][0]
            level = max(p['level'] for p in trainer['team'])
            is_champ = t in champions
            # Space names its Elite Four "Elite 4 ..."; Apocalypse's are its four fights from Lv 72 before the Champions
            is_e4 = 'Elite 4' in trainer['name'] or (not is_champ and level >= 72)
            name = fight_title(trainer['name'], label, is_champ, is_e4)
            groups.append(f'  {{ name: {json.dumps(name)}, level: {level}, ids: [{json.dumps(t)}] }}')
    FIGHTS_JS.write_text(
        '// Generated by tools/import_astro_trainers.py from the Space and Apocalypse fights; don\'t edit by hand.\n'
        '// Every fight of both post-game series in chain order, for key_fight_alerts.js (the same shape as key_fights.js).\n'
        '// Server scripts share one scope (global can only be set from startup scripts), so this is a plain constant.\n'
        'const RUN_AND_BUN_FIGHTS = [\n' + ',\n'.join(groups) + '\n]\n')


def main():
    written, fixed = [], {}
    with zipfile.ZipFile(DATA_ZIP) as z:
        names = [n for n in z.namelist() if not n.endswith('/')]
        fights = sorted({stem(n) for n in names if n.startswith('data/rctmod/trainers/') and FIGHT.match(stem(n))})
        for n in names:
            rel = n[len('data/rctmod/'):] if n.startswith('data/rctmod/') else None
            if rel is None:
                continue
            keep = ((rel.startswith('trainers/') or rel.startswith('mobs/trainers/single/')) and stem(rel) in fights) \
                or rel in [f'series/{s}.json' for s in SERIES] or rel == 'trainer_types/space.json'
            if not keep:
                continue
            content = z.read(n)
            data = json.loads(content)                # fail loudly on anything that isn't JSON
            if rel.startswith('trainers/'):
                changes = fix_team(data, stem(rel))
                if changes:
                    fixed[stem(rel)] = changes
                content = (json.dumps(data, indent=4, ensure_ascii=False) + '\n').encode()
            elif rel.startswith('mobs/trainers/single/') or rel.startswith('series/'):
                data['requiredSeries'] = REQUIRED_SERIES
                content = (json.dumps(data, indent=4, ensure_ascii=False) + '\n').encode()
            out = DATA_OUT / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(content)
            written.append(out)
        # Every fight needs its spawn data and must sit in one of the two series, so none of them can touch the cap
        for f in fights:
            mob = json.loads(z.read(f'data/rctmod/mobs/trainers/single/{f}.json'))
            assert mob['series'] and set(mob['series']) <= set(SERIES), (f, mob['series'])
            assert json.loads(z.read(f'data/rctmod/trainers/{f}.json')).get('team'), f
    skins = 0
    with zipfile.ZipFile(SKINS_ZIP) as z:
        for n in z.namelist():
            if n.startswith('assets/rctmod/textures/trainers/single/') and stem(n) in fights and n.endswith('.png'):
                out = ASSETS_OUT / n[len('assets/rctmod/'):]
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(z.read(n))
                written.append(out)
                skins += 1
    write_fight_list()
    # One hidden advancement per fight for the Run & Bun quests (tools/quest_book/add_run_and_bun.py): RCT only ships
    # "defeat" advancements for its own trainers. Same trigger as the stage advancements (campfiremons:stage/N).
    adv_dir = ROOT / 'kubejs/data/campfiremons/advancement/runbun'
    adv_dir.mkdir(parents=True, exist_ok=True)
    for old in adv_dir.glob('*.json'):
        old.unlink()
    for f in fights:
        (adv_dir / f'{f}.json').write_text(json.dumps({'criteria': {'beat_trainer': {'trigger': 'rctmod:defeat_count',
            'conditions': {'count': 1, 'entity': {'type': None}, 'trainer_ids': [f], 'trainer_type': None}}}},
            indent=4) + '\n')
    (DATA_OUT / 'license-astro-mons.txt').write_text(LICENSE + '\nChanged in these copies: every fight\'s spawn file and both '
        'series require the Radical Red series completed ("requiredSeries": [["radicalred"]]); every fight allows 2 bag items '
        'per side, as Radical Red\'s gyms do ("battleRules": {"maxItemUses": 2}); no fight Terastallizes ("canTera" and '
        '"teraTarget" taken out of "ai", "tera" out of each Pokémon\'s "gimmicks"); and in these teams, forms, held items and '
        'moves the data pack gives in a form RCT or Cobblemon don\'t read, and EVs it leaves out (the usual spread for '
        'the Pokémon\'s nature and moves):\n'
        + ''.join(f'- {t}: {"; ".join(c)}\n' for t, c in sorted(fixed.items())))
    for t, c in sorted(fixed.items()):
        print(f'fixed {t}: {"; ".join(c)}')
    print(f'{len(fights)} fights, {len(written) - skins} data files, {skins} skins '
          f'(no skin: {", ".join(f for f in fights if not (ASSETS_OUT / "textures/trainers/single" / (f + ".png")).exists())})')


if __name__ == '__main__':
    main()
