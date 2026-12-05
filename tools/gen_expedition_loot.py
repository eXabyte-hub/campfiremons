#!/usr/bin/env python3
"""Cobblemon Expeditions without Master Balls [asked for on 2026-12-05].

The pack's Master Ball is one per player, from the Stage 9 reward (DESIGN.md, Master Ball), but four of Expeditions'
loot tables have one: Distortion Rift and the three boss expeditions. Each of those entries becomes a command entry
(the mod's own feature: it runs as the claiming player, with {player}/{uuid}/{count} placeholders) at the same weight,
giving 3 of each EV vitamin through function campfiremons:expeditions/vitamins [chosen on 2026-12-05: "3 of each EV up item"].

Writes kubejs/data/cobblemon_expeditions/expedition_loot/<table>.json for the tables that had a Master Ball: copies of
the mod's own files with only those entries changed. Expeditions is All Rights Reserved; its page tells server owners to
change loot "in a datapack", and it was decided to ship this override in the pack (2026-12-05), with a notice beside it.
Every other loot table is left to the mod.

    python3 -I tools/gen_expedition_loot.py [path/to/cobblemon-expeditions-neoforge.jar]
Re-run after updating Expeditions: it reads the new jar's tables.
"""
import glob
import json
import os
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'kubejs/data/cobblemon_expeditions/expedition_loot'
FUNCTION = ROOT / 'kubejs/data/campfiremons/function/expeditions/vitamins.mcfunction'
DEFAULT_MODS = os.path.expanduser('~/.local/share/PrismLauncher/instances/Campfiremons (3)/minecraft/mods')
BANNED = 'cobblemon:master_ball'
VITAMINS = ['hp_up', 'protein', 'iron', 'calcium', 'zinc', 'carbos']
REPLACEMENT = {'command': 'function campfiremons:expeditions/vitamins', 'display': '3 of each EV vitamin',
               'icon': 'cobblemon:hp_up'}

NOTICE = """The expedition_loot files here are copies of Cobblemon Expeditions' own loot tables (by ZIPender,
https://modrinth.com/mod/cobblemon_expeditions, All Rights Reserved), with one change: each Master Ball entry is a
command entry at the same weight that gives 3 of each EV vitamin instead. The mod's page tells server owners to change
its loot in a datapack; this is that. Written by tools/gen_expedition_loot.py from the mod's jar; tables without a
Master Ball are left to the mod.
"""


def main():
    jar = sys.argv[1] if len(sys.argv) > 1 else sorted(glob.glob(os.path.join(DEFAULT_MODS, 'cobblemon-expeditions-neoforge-*.jar')))[-1]
    z = zipfile.ZipFile(jar)
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob('*.json'):
        old.unlink()
    changed = []
    for n in sorted(z.namelist()):
        if not (n.startswith('data/cobblemon_expeditions/expedition_loot/') and n.endswith('.json')):
            continue
        table = json.loads(z.read(n))
        swaps = 0
        for pool in table.get('pools', {}).values():
            for i, entry in enumerate(pool.get('entries', [])):
                if entry.get('item') == BANNED:
                    pool['entries'][i] = dict(REPLACEMENT, weight=entry.get('weight', 1), count=[1, 1])
                    swaps += 1
        assert BANNED not in json.dumps(table), n
        if swaps:
            (OUT / os.path.basename(n)).write_text(json.dumps(table, indent=4) + '\n')
            changed.append(f'{os.path.basename(n)[:-5]} ({swaps})')
    (OUT.parent / 'license.txt').write_text(NOTICE)
    FUNCTION.parent.mkdir(parents=True, exist_ok=True)
    FUNCTION.write_text('# Cobblemon Expeditions reward in place of a Master Ball (tools/gen_expedition_loot.py)\n'
                        + ''.join(f'give @s cobblemon:{v} 3\n' for v in VITAMINS))
    print(f'{os.path.basename(jar)}: Master Balls swapped in {", ".join(changed)}')


if __name__ == '__main__':
    main()
