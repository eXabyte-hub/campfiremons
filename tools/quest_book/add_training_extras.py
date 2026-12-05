#!/usr/bin/env python3
"""Adds Quick Battle and Party Extras quests to the Training chapter, in place [asked for on 2026-12-05].

Two optional read-and-tick quests as short spokes at the other spokes' radius, in the empty gaps between Mints and
Power Items and between Candy and Bottle Caps (first put between Power Items and Bottle Caps, which looked crowded),
each with its own text. Facts from Cobblemon Quick Battle 1.3.8 (its jar: refusals, key X from our
config/cobblemon_quick_battle.json, PP, damage on a loss) and Cobblemon Party Extras 1.8.15 (its page). Safe to re-run:
it does nothing once a quest with the same title is in the chapter.
    python3 tools/quest_book/add_training_extras.py
"""
from pathlib import Path

import new_chapter as nc
from snbt import Raw, dump, parse

bb = nc.bb
CHAPTER = nc.Q / 'chapters' / 'training.snbt'
HUB = '68284A4D9075EA4D'   # Training's hub

QUESTS = [  # (x, y, icon, title, subtitle, description)
    (-4.33, 2.5, 'cobblemon:poke_ball', 'Quick Battles', 'Press X at a wild Pokémon', [
        'Look at a wild Pokémon within 32 blocks and press &eX&r: the Pokémon selected in your party bar runs over and '
        'battles it in one go, with no battle screen.',
        '',
        'Before you press, the overlay shows its name, level, distance, the EVs it gives and your &echance to win&r. A win '
        'gives XP (up to your level cap) and EVs as a normal battle would. A loss hurts your Pokémon, and it can faint. '
        'Each one uses PP, and there\'s a 2 second wait between them.',
        '',
        'Shinies, legendaries, mythicals, Ultra Beasts and Paradox Pokémon can\'t be quick battled: battle and catch those '
        'the normal way. Change the key in the mod\'s settings, from the Mods menu.']),
    (4.33, 2.5, 'cobblemon:pokedex_red', 'Summary Extras', 'Know your team', [
        'Open a Pokémon\'s summary and hover over things:',
        '',
        '- Its &eability&r: what it does, its hidden ability and the others it can have.',
        '- Its &enature&r: which stat goes up and which goes down.',
        '- Its &etypes&r: every matchup, with weakness icons underneath.',
        '- Its &emoves&r: power, accuracy and what they do. The move swap list sorts what it can learn by level-up, egg '
        'and TM, with moves it isn\'t ready for greyed out.',
        '',
        'The &eAnalyze&r button checks your whole team: attack coverage, shared weaknesses, resistances and suggestions.']),
]


def main():
    text = CHAPTER.read_text()
    ch = parse(text)
    lang = parse(nc.LANG.read_text())
    have = {lang.get(f"quest.{q['id']}.title") for q in ch['quests']}
    todo = [q for q in QUESTS if q[3] not in have]
    if not todo:
        print('The Training extras are already in the book')
        return
    for c in nc.chapters().values():  # every ID in the book, so the new ones can't collide
        bb.USED.add(c[1]['id'])
        for q in c[1]['quests']:
            bb.USED.add(q['id'])
            for x in q.get('tasks', []) + q.get('rewards', []):
                bb.USED.add(x['id'])
        for x in c[1].get('images', []) + c[1].get('quest_links', []):
            bb.USED.add(x['id'])
    new_lang = {}
    for x, y, icon, title, sub, desc in todo:
        qid = bb.new_id()
        ch['quests'].append({'dependencies': [HUB], 'icon': {'id': icon}, 'id': qid, 'optional': Raw('true'),
                             'rewards': [bb.r_xp(1)], 'shape': 'hexagon', 'size': bb.d(1.2), 'tasks': [bb.t_check()],
                             'x': bb.d(x), 'y': bb.d(y)})
        new_lang[f'quest.{qid}.title'] = title
        new_lang[f'quest.{qid}.quest_subtitle'] = sub
        new_lang[f'quest.{qid}.quest_desc'] = desc
    CHAPTER.write_text(dump(ch) + '\n')
    lines = nc.LANG.read_text().splitlines()
    first_quest = next(i for i, l in enumerate(lines) if l.startswith('\tquest.'))
    out = []
    for k, v in new_lang.items():
        if isinstance(v, list):
            out.append(f'\t{k}: [')
            out += [f'\t\t{nc.snbt_string(s)}' for s in v]
            out.append('\t]')
        else:
            out.append(f'\t{k}: {nc.snbt_string(v)}')
    lines[first_quest:first_quest] = out
    nc.LANG.write_text('\n'.join(lines) + '\n')
    print(f'Added {len(todo)} quests to Training')


if __name__ == '__main__':
    main()
