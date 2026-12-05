#!/usr/bin/env python3
"""Adds the CobbleCuisine chapter to the live book, in place [asked for on 2026-12-04].

CobbleCuisine 2.2.0 (DESIGN.md, its row): a hub on meal powers, then three rows: getting cooking (Cobblemon's Campfire
Pot, Poké Beans, the Mixer), meals (roasted berries, curries, sandwiches, salads and sauces) and food for your
Pokémon (Poképuffs, Malasadas, shakes, café drinks). Read-and-tick quests apart from two items with one obvious
form (Bean Seeds, a Roasted Oran Berry): the pack has no FTB Filter System, so a task can't take "any curry".
Facts from the mod's jar and source (recipes, CobbleCuisineLootInjector, config). Its IV and Hidden Ability powers are
off in this pack (config/cobblecuisine.json), and the hub says so. Last in the Mods & Gear group. Safe to re-run: it
does nothing once the chapter exists.
    python3 tools/quest_book/add_cobblecuisine.py
"""
import new_chapter as nc

bb = nc.bb
MODS = '505FA8BFD14418AE'
C = 'cobblecuisine:'

HUB = ('CobbleCuisine', 'Cooking with powers', [
    'Curries, sandwiches, salads, cakes and drinks with powers. Eat one and for a few minutes it changes what turns up '
    'around you or how your Pokémon do: more Pokémon of a type or egg group, Tera types, bigger or smaller Pokémon, '
    'herds and alphas, better shiny odds, catch rates or EXP.',
    '',
    'A dish\'s tooltip lists its powers, and the seasonings you cook it with decide them. Only one meal\'s powers work '
    'at a time.',
    '',
    'Type powers only work where that type can spawn: an Ice-type meal does nothing in a desert.',
    '',
    'In this pack, meals don\'t raise IVs or Hidden Ability chances: Bottle Caps and the Ability Patch do those jobs.',
])

SETUP = [  # (icon, task item or None, title, subtitle, description)
    ('cobblemon:campfire_pot_red', None, 'Campfire Pot', 'Where meals are cooked', [
        'Cobblemon\'s Campfire Pot cooks most CobbleCuisine dishes. Craft one from copper ingots, glass and two apricorns '
        '(their colour is the pot\'s) and put it on a lit campfire.',
        '',
        'Add the recipe\'s ingredients, and seasonings like berries, beans, sauces and mints: they set the dish\'s '
        'powers. EMI shows every recipe.']),
    (C + 'bean_seeds', C + 'bean_seeds', 'Poké Beans', 'Grow your own', [
        'Break short grass for &eBean Seeds&r and plant them on farmland. A grown beanstalk gives back its seeds and a '
        'bean: red, orange, yellow, green, blue, indigo or violet. Village house chests have some too, two colours per '
        'kind of village.',
        '',
        'Beans go into many recipes. Feed them to your Pokémon, or sneak to eat one yourself: each colour has its own '
        'effect.',
        '',
        'Grass types in a pasture nearby harvest grown beanstalks and replant them, and Bug types make them grow '
        'faster.']),
    (C + 'mixer_red', None, 'Mixer', 'Drinks and shakes', [
        'Craft a &eMixer&r from iron ingots, glass and an apricorn, whose colour is the Mixer\'s. It blends drinks, '
        'apricorn juice and shakes, and only runs while it has a redstone signal: a lever does it.']),
]

MEALS = [  # (icon, task item or None, title, subtitle, description)
    (C + 'roasted_oran_berry', C + 'roasted_oran_berry', 'Roasted Berries', 'A quick snack', [
        'Roast a berry on a campfire (or in a furnace) for a snack with a small effect. Don\'t overdo them: some have '
        'side effects.',
        '',
        'The roasted type-resist berries and the Enigma Berry make Pokémon with that &eTera type&r turn up more.']),
    (C + 'mild_honey_curry', None, 'Curries', 'Spawn powers', [
        'Curries cooked in the Campfire Pot bring out Pokémon of a type or egg group, or with certain EV yields, Tera '
        'types or sizes, and some raise shiny odds, catch rates or EXP. Which, and how strongly, depends on the curry '
        'and its seasonings.']),
    (C + 'sweet_jam_sandwich', None, 'Sandwiches', 'More spawn powers', [
        'Sandwiches work like curries, with their own mix of powers. Stack seasonings of the same kind for a stronger '
        'effect.']),
    (C + 'mixed_vegetable_salad', None, 'Salads and Sauces', 'Herds and alphas', [
        'Salads made with sauces make herds or alpha Pokémon turn up more often, or less.',
        '',
        'Sauces are seasonings too: cook one into another dish to pass its power on. Some also make a dish\'s powers last '
        'longer.']),
]

POKEMON = [  # (icon, title, subtitle, description)
    (C + 'sweet_pokepuff', 'Poképuffs', 'Friendship', [
        'Give a Poképuff to one of your Pokémon to raise its friendship. Sneak to eat one yourself instead.']),
    (C + 'sweet_malasada', 'Malasadas', 'Friendship by flavour', [
        'Malasadas raise friendship too, by more when the Pokémon\'s nature likes the flavour (sweet, spicy, sour, dry or '
        'bitter).']),
    (C + 'low_red_shake', 'Shakes', 'EV training', [
        'Blend berries in the Mixer for shakes that raise a Pokémon\'s EVs when it drinks one. The berries decide which '
        'stats, from Low to High shakes, and Deluxe ones for more.']),
    (C + 'coffee', 'Café Drinks', 'From Café ReMix', [
        'The Mixer also makes Teddiursa Iced Coffee, Lilligant Floral Tea, Miltank Mix au Lait, Bouncy Brionne Soda, '
        'Fruit Punch and the Protein Smoothie, each with an effect of its own.']),
]


def main():
    ch = nc.NewChapter('cobblecuisine', MODS, 'CobbleCuisine', C + 'mild_honey_curry')
    if ch.path.exists():
        print('The CobbleCuisine chapter is already in the book')
        return
    hub = ch.quest(0, 0, C + 'mild_honey_curry', [bb.t_check()], [bb.r_xp(2)], *HUB, shape='gear', size=2.0)
    rows = [('cuisine_setup', [(i, t, ti, s, d) for i, t, ti, s, d in SETUP]),
            ('cuisine_meals', [(i, t, ti, s, d) for i, t, ti, s, d in MEALS]),
            ('cuisine_pokemon', [(i, None, ti, s, d) for i, ti, s, d in POKEMON])]
    x0, step, row_y = 3.6, 1.7, 2.6
    for r, (art, row) in enumerate(rows):
        y = (r - 1) * row_y
        for c, (icon, task, title, sub, desc) in enumerate(row):
            ch.quest(x0 + c * step, y, icon, [bb.t_item(task)] if task else [bb.t_check()], [bb.r_xp(2 if task else 1)],
                     title, sub, desc, shape='rsquare' if r == 0 else 'hexagon', deps=[hub], hide_lines=True,
                     optional=True)
        ch.banner(art, x0 + (len(row) - 1) * step / 2, y - 1.15, 0.7)
    ch.banner('cobblecuisine', x0 / 2 + 1.0, -row_y - 2.6, 1.4)
    cid = ch.write(ch.next_order_index())
    print(f'Added the CobbleCuisine chapter {cid}: {len(ch.quests)} quests')


if __name__ == '__main__':
    main()
