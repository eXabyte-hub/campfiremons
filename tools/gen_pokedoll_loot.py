#!/usr/bin/env python3
"""Pokédolls in more chests (asked for on 2026-12-03): kubejs/data/campfiremons/loot_table/pokedolls.json.

Pokeblocks (the unofficial NeoForge port) puts one of its items in a chest 30% of the time, but only in ~38 vanilla
chest tables (Pokeblocks.isLootTableTarget) and with LOOT_CHANCE hard-coded, so there's no config to raise. This pack
replaces most vanilla structures with modded ones (YUNG's, When Dungeons Arise, CobbleTowns...), so dolls were rare.
tools/gen_finds.py adds a modifier that rolls this table in every chest table the pack's finds use (its CHESTS), with
POKEDOLL_CHANCE; vanilla chests still get Pokeblocks' own roll as well.

The table copies Pokeblocks' own odds: each item's weight is its DollRarity weight (COMMON 500, UNCOMMON 300, RARE
150, EPIC 70, LEGENDARY 30, SHINY 5; GIGANTIC and UNCLASSIFIED 0, so never in chests), read from ModItems' bytecode
(each registration loads the item's name, then its rarity) with javap.

    python3 -I tools/gen_pokedoll_loot.py [path/to/mods]
Re-run after updating Pokeblocks, then tools/gen_finds.py if the chest list changed.
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'kubejs/data/campfiremons/loot_table/pokedolls.json'
DEFAULT_MODS = os.path.expanduser('~/.local/share/PrismLauncher/instances/Campfiremons (3)/minecraft/mods')
CLASSES = ['dev/mrshawn/pokeblocks/item/DollRarity.class', 'dev/mrshawn/pokeblocks/item/ModItems.class']


def javap(path):
    return subprocess.run(['javap', '-p', '-c', '-constants', path], capture_output=True, text=True, check=True).stdout


def rarity_weights(code):
    """DollRarity's static init: name, ordinal, display name, colour, weight, for each constant."""
    init = code[code.index('static {}'):]
    weights, name = {}, None
    for line in init.splitlines():
        m = re.search(r'// String ([A-Z_]+)$', line)
        if m and name is None:
            name, pushes = m.group(1), []
            continue
        if name is not None:
            p = re.search(r'(?:bipush|sipush)\s+(-?\d+)|iconst_(m1|\d)', line)
            if p:
                pushes.append(int(p.group(1)) if p.group(1) else (-1 if p.group(2) == 'm1' else int(p.group(2))))
            if 'putstatic' in line:
                weights[name] = pushes[-1]     # ordinal first, weight last
                name = None
    return weights


def item_rarities(code):
    """ModItems: each registration loads the item's name, then its DollRarity."""
    items, last = {}, None
    for line in code.splitlines():
        m = re.search(r'// String ([a-z0-9_]+)$', line)
        if m:
            last = m.group(1)
            continue
        r = re.search(r'Field dev/mrshawn/pokeblocks/item/DollRarity\.([A-Z_]+)', line)
        if r and last and last not in items:
            items[last] = r.group(1)
            last = None
    return items


def main():
    mods = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MODS
    jar = sorted(glob.glob(os.path.join(mods, 'pokeblocks-*.jar')))[-1]
    z = zipfile.ZipFile(jar)
    blocks = {Path(n).stem for n in z.namelist() if n.startswith('data/pokeblocks/loot_table/blocks/')}
    with tempfile.TemporaryDirectory() as tmp:
        for c in CLASSES:
            z.extract(c, tmp)
        weights = rarity_weights(javap(os.path.join(tmp, CLASSES[0])))
        rarities = item_rarities(javap(os.path.join(tmp, CLASSES[1])))
    entries = []
    for name, rarity in sorted(rarities.items()):
        w = weights.get(rarity, 0)
        if w > 0 and name in blocks:
            entries.append({'type': 'minecraft:item', 'name': f'pokeblocks:{name}', 'weight': w})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({'type': 'minecraft:chest', 'pools': [{'rolls': 1, 'entries': entries}]}, indent=2) + '\n')
    by = {}
    for name, rarity in rarities.items():
        if name in blocks:
            by[rarity] = by.get(rarity, 0) + 1
    print(f'{os.path.basename(jar)}: rarity weights {weights}')
    print(f'{len(entries)} items in {OUT.relative_to(ROOT)} (by rarity, all items: {by})')


if __name__ == '__main__':
    main()
