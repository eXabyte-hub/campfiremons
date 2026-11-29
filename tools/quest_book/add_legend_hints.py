#!/usr/bin/env python3
"""Where-to-find hints on the catch quests of the legendaries the pack itself gives a source (asked for on
2026-11-28): the wild spawns in tools/gen_legend_spawns.py, the Raid Dens bosses and the summon items. Writes a
quest_desc into config/ftbquests/quests/lang/en_us.snbt for every "Catchable from Stage N" quest with that title,
in place (quest IDs and progress are untouched). Re-running replaces the hints it wrote before.
Run from the repo root, then tools/quest_book/validate.py.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gen_legend_spawns import SPAWNS  # noqa: E402

LANG = Path("config/ftbquests/quests/lang/en_us.snbt")
NAMES = {"tapukoko": "Tapu Koko", "tapulele": "Tapu Lele", "tapubulu": "Tapu Bulu", "tapufini": "Tapu Fini",
         "typenull": "Type: Null"}
MARK = "&r&r"  # invisible in game; marks the hints this tool wrote, so re-runs replace them

# Wild spawns tied to weather, time of day or the moon get a pointer to the Weather Report [asked for on 2026-11-29]
WEATHERED = {sp for sp, _l, _p, c, _pct, _why in SPAWNS
             if {"isRaining", "isThundering", "timeRange", "moonPhase"} & set(c)}
HINTS = {NAMES.get(sp, sp.capitalize()): f"{MARK}Turns up wild, rarely: {why}." +
         (" A &eWeather Report&r says when." if sp in WEATHERED else "") for sp, _l, _p, _c, _pct, why in SPAWNS}
HINTS.update({
    "Zygarde": f"{MARK}A ★6 Raid Den boss (Stage 7 dens).",
    "Terapagos": f"{MARK}A ★6 Raid Den boss (Stage 7 dens).",
    "Koraidon": f"{MARK}A ★6 Raid Den boss (Stage 7 dens).",
    "Miraidon": f"{MARK}A ★6 Raid Den boss (Stage 7 dens).",
    "Mewtwo": f"{MARK}A ★7 Raid Den boss (Stage 8 dens).",
    "Necrozma": f"{MARK}A ★7 Raid Den boss (Stage 8 dens).",
    "Magearna": f"{MARK}Build a &eSoul-Heart&r in a Create Mechanical Crafter and use it to summon Magearna.",
    "Genesect": f"{MARK}Build a &eGenesect Drive&r in a Create Mechanical Crafter and use it to summon Genesect.",
    "Pecharunt": f"{MARK}Mix a &ePoisoned Mochi&r (Potato Mochi, a Poisonous Potato and a Fermented Spider Eye, "
                 f"heated) and use it to summon Pecharunt.",
    "Type: Null": f"{MARK}Buy a &eBeast Memory&r in the Battle Tower's BP shop and use it to summon Type: Null.",
    "Silvally": f"{MARK}Evolve a Type: Null with high friendship.",
})
# Legendary Monuments' summons [asked for on 2026-11-29]: read from its recipes, loot tables, item tooltips and
# messages (its Arc Phone quest list only names them; the steps are in its code). Places are its structures;
# its Arc Phone tracks them.
LM = "Legendary Monuments: "
HINTS.update({
    "Articuno": f"{MARK}{LM}craft an &eUrn of Frost&r (bricks, gunpowder, an Ice Stone, Netherite Scrap), charge it by beating Ice-type Pokémon, then right-click it. Add a Dyna Fruit to the urn for Galarian Articuno.",
    "Zapdos": f"{MARK}{LM}craft an &eUrn of Storms&r (bricks, gunpowder, a Thunder Stone, Netherite Scrap), charge it by beating Electric-type Pokémon, then right-click it. Add a Dyna Fruit to the urn for Galarian Zapdos.",
    "Moltres": f"{MARK}{LM}craft an &eUrn of Embers&r (bricks, gunpowder, a Fire Stone, Netherite Scrap), charge it by beating Fire-type Pokémon, then right-click it. Add a Dyna Fruit to the urn for Galarian Moltres.",
    "Raikou": f"{MARK}{LM}fill a PokéTreat Box with berries to make a &eRaikou Treat&r (recipe in EMI) and use it at the Burned Tower.",
    "Entei": f"{MARK}{LM}fill a PokéTreat Box with berries to make an &eEntei Treat&r (recipe in EMI) and use it at the Burned Tower.",
    "Suicune": f"{MARK}{LM}fill a PokéTreat Box with berries to make a &eSuicune Treat&r (recipe in EMI) and use it at the Burned Tower.",
    "Lugia": f"{MARK}{LM}combine the Arctic, Zap and Molten Stones (earned from Articuno, Zapdos and Moltres) into a &eVortex Stone&r and take it to Lugia's temple.",
    "Ho-Oh": f"{MARK}{LM}combine the Red, Blue and Yellow Feathers (earned from Entei, Suicune and Raikou) into a &eRainbow Feather&r and take it to the Bell Tower.",
    "Celebi": f"{MARK}{LM}craft a &eGS Ball&r (4 Yellow Apricorns, Netherite Scrap) and use it on an Ilex Shrine in the woods.",
    "Mew": f"{MARK}{LM}find an &eOld Sea Map&r (chests on Liberty Island and in Thalic ruins) and use it on the Final Island.",
    "Regirock": f"{MARK}{LM}in the Snowpoint Temple, a &eRock Golem Key&r (a Rock Gem and Rock Golem Ingots, made with Golem Scrap smelted from Ancient Rubble) opens Regirock's room.",
    "Regice": f"{MARK}{LM}in the Snowpoint Temple, an &eIce Golem Key&r (an Ice Gem and Ice Golem Ingots, made with Golem Scrap smelted from Ancient Rubble) opens Regice's room.",
    "Registeel": f"{MARK}{LM}in the Snowpoint Temple, a &eSteel Golem Key&r (a Steel Gem and Steel Golem Ingots, made with Golem Scrap smelted from Ancient Rubble) opens Registeel's room.",
    "Regieleki": f"{MARK}{LM}in the Snowpoint Temple, an &eElectric Golem Key&r (an Electric Gem and Electric Golem Ingots, made with Golem Scrap) opens the Regieleki and Regidrago room.",
    "Regidrago": f"{MARK}{LM}in the Snowpoint Temple, a &eDragon Golem Key&r (a Dragon Gem and Dragon Golem Ingots, made with Golem Scrap) opens the Regieleki and Regidrago room.",
    "Regigigas": f"{MARK}{LM}in the Snowpoint Temple, the &eTitan Key&r, made from the five Regi Tablets, opens Regigigas's room.",
    "Latias": f"{MARK}{LM}fill a PokéTreat Box with berries to make a &eLatias Treat&r (recipe in EMI) and use it on the Southern Island.",
    "Latios": f"{MARK}{LM}fill a PokéTreat Box with berries to make a &eLatios Treat&r (recipe in EMI) and use it on the Southern Island.",
    "Uxie": f"{MARK}{LM}complete the trial at Lake Acuity for a &eProof of Conquest (U)&r, then right-click it.",
    "Mesprit": f"{MARK}{LM}complete the trial at Lake Verity for a &eProof of Conquest (M)&r, then right-click it.",
    "Azelf": f"{MARK}{LM}complete the trial at Lake Valor for a &eProof of Conquest (A)&r, then right-click it.",
    "Dialga": f"{MARK}{LM}combine Uxie's Claw, Azelf's Fang and Mesprit's Plume (earned from the lake trio) into a &eRed Chain&r and use it at the Spear Pillar.",
    "Palkia": f"{MARK}{LM}combine Uxie's Claw, Azelf's Fang and Mesprit's Plume (earned from the lake trio) into a &eRed Chain&r and use it at the Spear Pillar.",
    "Giratina": f"{MARK}{LM}reach the Distortion World (Turnback Cave is the way in) and find Giratina's island.",
    "Heatran": f"{MARK}{LM}craft a &eMagma Stone&r (7 Magma Blocks, 2 Netherite Scrap) and use it in Heatran's cave in the Nether.",
    "Cresselia": f"{MARK}{LM}craft a Dream Catcher (Dream String, from beating Pokémon at night) and sleep: pleasant dreams leave &eLunar Feathers&r. Five make a Fullmoon Whistle that summons Cresselia.",
    "Darkrai": f"{MARK}{LM}craft a Dream Catcher (Dream String, from beating Pokémon at night) and sleep: nightmares leave &eNightmare Essence&r. Five make a Newmoon Whistle that summons Darkrai.",
    "Arceus": f"{MARK}{LM}combine the Space, Time and Antimatter Globes with the Celestica Flute (Turnback Cave) into the &eAzure Flute&r. It takes you to the Hall of Origin.",
    "Victini": f"{MARK}{LM}find a &eLiberty Pass&r (chests in Thalic ruins) and take it to Liberty Island.",
    "Cobalion": f"{MARK}{LM}find all of Cobalion's footprints around the world. It appears when you find the last one.",
    "Terrakion": f"{MARK}{LM}find all of Terrakion's footprints around the world. It appears when you find the last one.",
    "Virizion": f"{MARK}{LM}find all of Virizion's footprints around the world. It appears when you find the last one.",
    "Keldeo": f"{MARK}{LM}cook a &eCurry of Justice&r in a Cooking Pot from the Swords of Justice's favourite snacks, then right-click it.",
    "Reshiram": f"{MARK}{LM}nine Light Stone Shards (chests in its ruins and temples) make a &eLight Stone&r; use it with a Fire Gem to bring back Reshiram.",
    "Zekrom": f"{MARK}{LM}nine Dark Stone Shards (chests in its ruins and temples) make a &eDark Stone&r; use it with an Electric Gem to bring back Zekrom.",
    "Kyurem": f"{MARK}{LM}bring the &eTruth Bottle&r and the &eIdeals Bottle&r together to Kyurem's cave.",
    "Meloetta": f"{MARK}{LM}restore the &eDisc of the First Song&r from nine fragments (found in its chests) and play it at the amphitheater's jukebox.",
    "Xerneas": f"{MARK}{LM}awaken it at the Tree of Life.",
    "Yveltal": f"{MARK}{LM}it sleeps in a cocoon somewhere in the world; find the cocoon to wake it.",
    "Hoopa": f"{MARK}{LM}at the Hoopa Pyramid. Hoopa Unbound guards it and can't be caught; beating it is the way to its Prison Bottle.",
    "Cosmog": f"{MARK}{LM}craft a &eCosmic Catalyst&r and fill it with Cosmic Dust found around the world. Cosmog appears when it's full.",
    "Cosmoem": f"{MARK}Evolve Cosmog at level 43.",
    "Solgaleo": f"{MARK}Evolve Cosmoem at level 53 in the day.",
    "Lunala": f"{MARK}Evolve Cosmoem at level 53 at night.",
    "Marshadow": f"{MARK}{LM}mix Shadow Ichor, a Shadowy Cowl and an Old Fighter's Towel in a cauldron (the cowl and towel turn up in Galar's temple chests).",
    "Meltan": f"{MARK}{LM}craft a &eMeltan Box&r (redstone and lapis blocks, iron, a Golem Ingot, a Netherite Ingot) and use it.",
    "Melmetal": f"{MARK}{LM}feed a Meltan 64 Meltan Candy, then it can evolve.",
    "Kubfu": f"{MARK}{LM}earn Kubfu at the dojo towers in a traditional village.",
    "Urshifu": f"{MARK}Use a Scroll of Darkness or a Scroll of Waters on Kubfu (Legendary Monuments' dojo towers).",
    "Zacian": f"{MARK}{LM}at the Throne Room of Knightly Heroes, the Hero Sword and a Totem of Undying summon Zacian (a Rusted Sword is where it starts).",
    "Zamazenta": f"{MARK}{LM}at the Throne Room of Knightly Heroes, the Hero Shield and a Totem of Undying summon Zamazenta (a Rusted Shield is where it starts).",
    "Eternatus": f"{MARK}{LM}find its cocoon and wake it with Galar Particles (mined from Galar Particle ore).",
    "Calyrex": f"{MARK}{LM}help Calyrex at the Crown Shrine find its steed (an Iceroot or Shaderoot Carrot calls one) to earn it.",
    "Glastrier": f"{MARK}{LM}grow an &eIceroot Carrot&r (seeds from Calyrex's and Regice's chests; plant on farmland in a snowy biome) and use it at the steed pedestal.",
    "Spectrier": f"{MARK}{LM}grow a &eShaderoot Carrot&r (seeds from Calyrex's and Thalic chests; plant on Thalic Farmland) and use it at the steed pedestal.",
    "Enamorus": f"{MARK}{LM}write a &eLove Letter&r (paper and the Essences of Love, Friendship and Altruism) and use it. It's likelier shiny if someone else wrote it.",
    "Wo-Chien": f"{MARK}{LM}find the Grasswither Shrine (a Grasswither Seal points the way) and the Ominous Stakes around it.",
    "Chien-Pao": f"{MARK}{LM}find the Icerend Shrine (an Icerend Seal points the way) and the Ominous Stakes around it.",
    "Ting-Lu": f"{MARK}{LM}find the Groundblight Shrine (a Groundblight Seal points the way) and the Ominous Stakes around it.",
    "Chi-Yu": f"{MARK}{LM}find the Firescourge Shrine (a Firescourge Seal points the way) and the Ominous Stakes around it.",
    "Rayquaza": f"{MARK}Catchable only after the Champion. Very rare: high in the outer End, on the roofs of End City towers. A &eJade Orb&r "
                f"(Dragon's Breath, a Dragon Head, a Nether Star, an Elytra and emerald blocks) used up there "
                f"calls it, but only 1 time in 4, and the orb is used up either way.",
})


def main():
    text = LANG.read_text(encoding="utf-8")
    titles = dict(re.findall(r'\tquest\.([0-9A-F]{16})\.title: "([^"]*)"', text))
    subs = dict(re.findall(r'\tquest\.([0-9A-F]{16})\.quest_subtitle: "([^"]*)"', text))
    done = 0
    for qid, title in titles.items():
        if title not in HINTS or not subs.get(qid, "").startswith("Catchable from Stage"):
            continue
        line = f'\tquest.{qid}.quest_desc: ["{HINTS[title]}"]\n'
        pat = re.compile(rf'\tquest\.{qid}\.quest_desc: \[.*?\]\n', re.S)
        if pat.search(text):
            if MARK not in pat.search(text).group(0):
                print(f"skipped {title} ({qid}): it already has its own description")
                continue
            text = pat.sub(line.replace('\\', '\\\\'), text, count=1)
        else:
            text = text.replace(f'\tquest.{qid}.quest_subtitle:', line + f'\tquest.{qid}.quest_subtitle:', 1)
        done += 1
    LANG.write_text(text, encoding="utf-8")
    missing = sorted(set(HINTS) - {titles[q] for q in titles if titles[q] in HINTS})
    print(f"{done} quest hints written" + (f"; no quest for {missing}" if missing else ""))


if __name__ == "__main__":
    main()
