#!/usr/bin/env python3
"""Adds the Expeditions chapter (Cobblemon Expeditions) to the live book, in place [asked for on 2026-12-05].

A hub (craft a Copper Expedition Board), a row on how expeditions work, a chain of board upgrades (each an item task)
and a row on modes, augments, bosses and commands. Facts from the mod's Modrinth page and jar (1.8.3); the pack's own
changes (no Master Balls, XP within the level cap) are said where they matter. In the Guide group right after Pasture
Jobs: later Guide chapters move down one. Safe to re-run: it does nothing once the chapter exists, and --replace
rebuilds it (only before it's released: new IDs reset progress on its quests).
    python3 tools/quest_book/add_expeditions.py [--replace]
"""
import sys

import new_chapter as nc

bb = nc.bb
GUIDE = '502FAE08F3920C75'
AFTER = 'pasture_jobs'
E = 'cobblemon_expeditions:'

HUB = ('Expeditions', 'Send your Pokémon out', [
    'Send Pokémon from your &ePC&r on timed expeditions. They come back with items, Pokémon XP and CobbleDollars, and '
    'expeditions keep running while you\'re offline.',
    '',
    'Craft a &eCopper Expedition Board&r from 7 copper ingots, a sheet of paper and a bookshelf. Place it with room 3 '
    'blocks wide and 2 tall, then right-click it.',
])

BASICS = [  # (icon, title, subtitle, description)
    ('minecraft:clock', 'Sending a Team', 'Pick, send, claim', [
        'At the board, pick an expedition, then pick Pokémon from your PC: party Pokémon can\'t go. When the timer ends, '
        'claim the rewards at any board.',
        '',
        'A Pokémon on an expedition stays locked in your PC until it\'s back: it can\'t be sent out, battled, traded or '
        'released. &e/expedition check&r shows what\'s running and &e/expedition rewards&r what\'s waiting.']),
    ('minecraft:compass', 'Success and Rewards', 'Great, Success, Partial, Fail', [
        'Your chance compares your team\'s power with the expedition\'s target. Power comes from type matchups, IVs, EVs '
        'and team size: well-trained Pokémon do better.',
        '',
        'The outcome is Great, Success, Partial or Fail, and better outcomes give more and better loot. Pokémon XP keeps to '
        'your level cap, as in battle.']),
    ('minecraft:magma_block', 'Hazards', 'Bring the right types', [
        'Some expeditions have hazards: heat, cold, toxic, cave-in, aquatic, electric or dark. Bring a type that counters '
        'them, or your team loses power.']),
    ('minecraft:red_bed', 'Fatigue', 'Give them a rest', [
        'Each expedition adds 1 fatigue to every Pokémon on it (2 for bosses). Each level of fatigue cuts that Pokémon\'s '
        'power by 10%, and at 5 it can\'t go out. Fatigue drops by 1 every hour.']),
]

BOARDS = [  # (block, title, rank, recipe, bonus)
    ('iron_expedition_board', 'Iron Board', 4, 'your Copper Board, 2 iron blocks and 6 iron ingots',
     'It\'s 5% faster and adds Cave Delve and Berry Grove Harvest.'),
    ('gold_expedition_board', 'Gold Board', 9, 'your Iron Board, 2 gold blocks and 6 gold ingots',
     'It\'s 5% faster, has an extra slot and a better chance of Great, and adds Volcanic Survey and Deep Sea Dive.'),
    ('diamond_expedition_board', 'Diamond Board', 15, 'your Gold Board, 2 diamond blocks and 6 diamonds',
     'It\'s 8% faster, has an extra slot, more power and rarer loot, and adds Frozen Ruins and the first boss, '
     'Titan\'s Den.'),
    ('netherite_expedition_board', 'Netherite Board', 18, 'your Diamond Board, 4 netherite ingots and 4 obsidian',
     'The best board: 10% faster, 2 extra slots, more power, rarer loot and hazards hurt less. It adds Distortion Rift '
     'and the bosses Ultra Wormhole and Legendary Sighting.'),
]

MORE = [
    ('minecraft:writable_book', 'Modes', 'One at a time', [
        'Each board adds modes, and one is on at a time: change it whenever you like. For example Rapid Deployment is '
        'faster with less loot, Deep Scavenging is slower with more, Safe Operations halves hazards, and Training Detail '
        '(Diamond Board) gives lots more Pokémon XP for less loot.']),
    ('minecraft:amethyst_shard', 'Augments', 'Paid upgrades', [
        'Buy augments at the board and switch each one on or off:',
        '',
        '- Swift Feather (16 feathers): 15% faster.',
        '- Lucky Charm (4 rabbit\'s feet): more and better loot.',
        '- Power Crystal (16 amethyst shards): more power and success.',
        '- Soothing Bell (a bell): 1 less fatigue per expedition.',
        '- Scholar\'s Lens (a spyglass): more rank XP.']),
    ('minecraft:enchanted_golden_apple', 'Boss Expeditions', 'Titans, wormholes, legends', [
        'Titan\'s Den, Ultra Wormhole and Legendary Sighting cost an enchanted golden apple, need at least 3 Pokémon and '
        'have a 20-hour cooldown. Their loot is the best: Ability Patches, Choice items, Life Orbs, Focus Sashes, mints '
        'and Nether Stars.',
        '',
        'In this pack, where they would give a Master Ball they give 3 of each EV vitamin instead: Master Balls only come '
        'from becoming Champion.']),
]


def main():
    ch = nc.NewChapter('expeditions', GUIDE, 'Expeditions', E + 'copper_expedition_board')
    if ch.path.exists() and '--replace' in sys.argv:
        ch.remove()
    if ch.path.exists():
        print('The Expeditions chapter is already in the book')
        return
    after = int(str(ch.existing[AFTER][1]['order_index']))
    hub = ch.quest(0, 0, E + 'copper_expedition_board', [bb.t_item(E + 'copper_expedition_board')], [bb.r_xp(3)], *HUB,
                   shape='gear', size=2.0)
    x0, step = 3.4, 1.7
    for i, (icon, title, sub, desc) in enumerate(BASICS):
        ch.quest(x0 + i * step, -2.6, icon, [bb.t_check()], [bb.r_xp(1)], title, sub, desc, shape='rsquare',
                 deps=[hub], hide_lines=True, optional=True)
    ch.banner('exp_basics', x0 + (len(BASICS) - 1) * step / 2, -3.75, 0.7)
    prev = hub
    for i, (block, title, rank, recipe, bonus) in enumerate(BOARDS):
        desc = [f'Upgrade a placed board with its &eUpgrade&r button: it takes {recipe}. Hover the button to see what '
                'you\'re missing.', '', bonus, '', f'Its expeditions need &erank {rank}&r. Rank goes up with every '
                'expedition, and also brings more slots: one more at rank 8 and another at rank 18.']
        prev = ch.quest(x0 + i * step, 0, E + block, [bb.t_item(E + block)], [bb.r_xp(2 + i)], title, f'Rank {rank}',
                        desc, shape='hexagon', size=1.1, deps=[prev])
    ch.banner('exp_boards', x0 + (len(BOARDS) - 1) * step / 2, -1.15, 0.7)
    for i, (icon, title, sub, desc) in enumerate(MORE):
        ch.quest(x0 + i * step, 2.6, icon, [bb.t_check()], [bb.r_xp(1)], title, sub, desc, shape='rsquare',
                 deps=[hub], hide_lines=True, optional=True)
    ch.banner('exp_more', x0 + (len(MORE) - 1) * step / 2, 1.45, 0.7)
    ch.banner('expeditions', 0, -4.9, 1.4)
    # Right after Pasture Jobs in the Guide group: later Guide chapters move down one
    for f, c in ch.existing.values():
        if c.get('group') == GUIDE and int(str(c['order_index'])) > after:
            text = f.read_text()
            old = f"\torder_index: {c['order_index']}\n"
            assert old in text, f.name
            f.write_text(text.replace(old, f"\torder_index: {int(str(c['order_index'])) + 1}\n", 1))
    cid = ch.write(after + 1)
    print(f'Added the Expeditions chapter {cid}: {len(ch.quests)} quests')


if __name__ == '__main__':
    main()
