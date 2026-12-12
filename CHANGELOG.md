# Changelog

Each `## vX.Y.Z` section becomes that version's GitHub Release notes (`tools/release/build.py`).

## v0.1.79

Already playing? Just press Play: the pack updates itself.

- **Season 2: the Unbound league.** A third league for Champions, and the hardest one here. Rival Wayne, 8 gym
  leaders, Team Shadow and the Light of Ruin, an Elite Four and Champion Jax: 30 fights from level 19 to 84, then 18
  optional ones up to level 95. Every Pokémon you face has perfect IVs and full EVs, most teams Mega Evolve, and
  every trainer uses the Run & Bun AI. You can use 2 bag items per fight.
- **Everyone starts together.** Unbound opens on Saturday 19 December at 6:00 pm Brisbane time. From then,
  `/series unbound` starts it. It's a fresh run: your level cap starts at 19, so raise a new team for it. Until it
  opens, `/series` shows the countdown, and you get a reminder when you join.
- **A quest for every fight.** The new Unbound chapter, in Gym Challenge, has all 48 fights in order, each with the
  team's size, levels and ace and where it turns up. You get a chat alert when your next fight arrives.
- **Wins are announced.** Beating an Unbound gym leader, an Elite Four member or the Champion is announced in chat
  and on Discord.
- **Space and Apocalypse fights no longer freeze.** Their trainers no longer Terastallize, which was stopping
  battles part-way through. Mega Evolution is unchanged.

## v0.1.78

Already playing? Just press Play: the pack updates itself.

- **Released Pokémon give back their items.** Releasing a Pokémon from your party or PC used to throw away whatever
  it was holding. Now its held item (and any cosmetic item) goes back into your inventory, or drops at your feet if
  your inventory is full.

## v0.1.77

Already playing? Just press Play: the pack updates itself.

- **Run & Bun fights allow 2 items.** Like Radical Red's gyms, Space and Apocalypse fights now let you use 2 items
  from your bag per battle. Before, you could heal as often as you liked.
- **Space Misty and Janine hit harder.** Five of their Pokémon had no training (EVs) at all, unlike every other
  Pokémon in both series. They now have full spreads.

## v0.1.76

Already playing? Just press Play: the pack updates itself.

- **Colorful Hearts.** Extra health no longer stacks rows of hearts up the screen. Past ten hearts, your health
  shows as one row of coloured hearts, with a new colour for each extra ten. AppleSkin's healing preview still
  shows on top.

## v0.1.75

Already playing? Just press Play: the pack updates itself.

- **Run & Bun quests no longer wait for a tick.** The quest at the start of the Run & Bun chapter now completes itself
  once you're Champion. It used to need ticking, and until it was, the Space and Apocalypse fight quests stayed locked
  and didn't count your wins.
- **No spawn alert for fights you've already beaten.** Trainers you've beaten can still turn up for a rematch, but the
  chat alert is now only for your next fight.

## v0.1.74

Already playing? Just press Play: the pack updates itself.

- **Series progress now survives restarts.** Switching between Space, Apocalypse, Radical Red and freeroam with
  `/series` kept your progress in each one, but only until the server restarted: after that, only the series you were
  in still had its beaten trainers. Now each series' progress is saved when you leave it and comes back when you
  return. If you lost progress this way, tell an admin what you'd beaten and it can be put back.
- **The Trainer Association is closed.** Starting a series with its trades wiped your beaten trainers in every series,
  Radical Red included. Use `/series` instead once you've finished Radical Red.
- **Quick Battle's panel hides during battles.** Its target panel no longer sits on top of the battle screen; it
  comes back when the battle ends.
- **`/sins` takes the Ring of the Seven Deadly Sins off.** It won't come off by hand (that's its curse), and its
  boosts can make building awkward. `/sins off` puts it in your inventory, and `/sins on` puts it back on, with its
  level kept.
- **Cobblemon PC Plus.** The PC gets a List view of every box at once, filters (type, level, IVs, EVs, nature,
  ability, shiny and more), sorting by level, Pokédex number or any stat, favourites and type icons.
- **Bug-type pollinators toned down.** Crops, berries and apricorns near a pasture with a Bug type now grow about one
  and a half times as fast, instead of twice as fast.

## v0.1.73

Already playing? Just press Play: the pack updates itself.

- **Quick Battle's target arrows are off.** The red arrows either side of the Pokémon you're looking at no longer
  show; the info panel with its level and your chance to win still does. Want them back? Mods, Cobblemon Quick
  Battle, Config, then Show Reticle under UI Settings.

## v0.1.72

Already playing? Just press Play: the pack updates itself.

- **Fixed joining the server.** v0.1.71 left Cobblemon Party Extras off the server, but it has to be on both sides,
  so nobody could connect. It's on the server now, which also turns on its party presets: save your team and load it
  back from your PC later.

## v0.1.71

Already playing? Just press Play: the pack updates itself.

- **Cobblemon Party Extras.** The summary screen gets tooltips for abilities (including hidden ones), natures and
  types, with every type matchup and weakness icons under your Pokémon's types. Move tooltips show power and
  accuracy, the move swap screen lists the moves a Pokémon can learn by level, egg and TM, and an Analyze button
  checks your whole team's coverage, shared weaknesses and resistances.
- **Cobblemon Quick Battle.** Look at a wild Pokémon and press **X** to have your lead Pokémon knock it out without a
  full battle, like Let's Go in Scarlet and Violet. It shows the odds of winning first, and gives XP and EVs as
  usual, within your level cap. Shinies, legendaries, mythicals, Ultra Beasts and Paradox Pokémon can't be quick
  battled, so you never knock out one you'd want to catch.
- **Legendary structures for everyone.** The items on show in display cases in legendary structures (the Regi golem
  ingots in the Snowpoint Temple, the Mind Plate in Hoopa's pyramid, memories, plates and more) now give every player
  their own copy: right-click to take yours, and the original stays for the next player. Cases someone already emptied
  stay empty.
- **Cobblemon Expeditions.** Craft an Expedition Board (copper ingots, paper and a bookshelf) and send Pokémon from
  your PC on timed expeditions that carry on while you're offline. They come back with items, XP and CobbleDollars,
  and you rank up to harder expeditions and better boards. Where an expedition would have given a Master Ball, it
  gives 3 of each EV vitamin (HP Up, Protein, Iron, Calcium, Zinc, Carbos): Master Balls still come only from
  becoming Champion. Expedition XP keeps to your level cap.
- **Quests for the new mods.** A new Expeditions chapter in the Guide, right after Pasture Jobs, takes you from your
  first board to boss expeditions, and the Training chapter has two new quests on Quick Battles and the summary
  screen's new tooltips and team analyzer.

## v0.1.70

Already playing? Just press Play: the pack updates itself.

- **Run & Bun fights announce themselves.** When your next Space or Apocalypse fight turns up in the wild, you get
  a chat message saying who it is and roughly how far away and in which direction, like the rival and Team Rocket
  fights.
- **Pasture workers grow CobbleCuisine's beans.** Grass types in a pasture harvest grown beanstalks and replant
  them, like other crops, and Bug types make them grow faster.

## v0.1.69

Already playing? Just press Play: the pack updates itself.

- **Run & Bun: two post-game series.** Finished Radical Red? Take on Space or Apocalypse: gym leaders, an Elite Four
  and a Champion (two in Apocalypse), levels 13 to 100, with competitive teams and the Run & Bun battle AI, which plays
  like a strong human player. Type `/series space` or `/series apocalypse` to start one: it's a fresh run, with your
  level cap starting again at the series' first fight, so bring a new team. `/series freeroam` gives your main team
  back (no level cap steps) and `/series radicalred` returns you to Radical Red. Switching never loses progress: your
  stage, unlocks, quests, Radical Red and each series carry on where you left them. `/series` shows where you are.
  The new **Run & Bun** chapter at the end of Gym Challenge explains it all and tracks every fight.
- **CobbleCuisine.** Curries, sandwiches, salads, Poké Puffs, Malasadas, berry shakes and café drinks, made from
  berries, Poké Beans (seeds come from short grass) and vanilla food. Eat them to make Pokémon of a type or egg group
  spawn more, or Tera types, sizes, herds and alphas; to raise shiny odds, catch rates or EXP; Puffs and Malasadas raise
  friendship and shakes raise EVs. Roast berries on a campfire for a snack. Its IV and Hidden Ability boosts are
  switched off, since Bottle Caps and the Ability Patch do those jobs here. Its own chapter at the end of Mods & Gear
  shows you how.
- **Calling a thunderstorm now says so in chat.** It already worked in v0.1.68, but nothing told you: everyone now
  sees who called the storm, and the thrower is told why when it can't be called (no rain, or a rod under cover).

## v0.1.68

Already playing? Just press Play: the pack updates itself.

- **Fixed: calling a thunderstorm did nothing.** While it's raining, a trident with Channeling thrown at a lightning
  rod out in the rain now turns the rain into a thunderstorm, as v0.1.67 meant it to.

## v0.1.67

Already playing? Just press Play: the pack updates itself.

- **Call a thunderstorm.** While it's raining, throw a trident with Channeling at a lightning rod that's out in the
  rain: the rain turns into a thunderstorm, for as long as the rain was going to last (at least 5 minutes). Kyogre,
  Thundurus, Tapu Koko and Zeraora only come out in thunderstorms.

## v0.1.66

Already playing? Just press Play: the pack updates itself.

- **Fixed: Kyogre never spawned.** It's meant to turn up, rarely, on the surface of deep oceans in a thunderstorm, but
  it's too big for the space Cobblemon checks before spawning a Pokémon, so it never could. Now it can.

## v0.1.65

Already playing? Just press Play: the pack updates itself.

- **More Pokédolls.** They now turn up in modded structure chests too (YUNG's dungeons, strongholds and fortresses,
  When Dungeons Arise, Cobblemon ruins and more), not just vanilla ones: about one chest in three. Vanilla chests
  get an extra chance on top of the one they had.

## v0.1.64

Already playing? Just press Play: the pack updates itself.

- **Fixed: being kicked or stuck in mid-air when a wild Pokémon spawned near you.** A bug in v0.1.63's check that keeps
  wild Pokémon off the Battle Stadium's island could break the server's update of your character.

## v0.1.63

Already playing? Just press Play: the pack updates itself.

- **Three shots per raid den.** Each den now allows three raids, won or lost, then closes until it resets (every
  2 hours, when its tier and boss also change). Before, a lost raid could be retried as many times as you liked.
- **The Battle Stadium.** An open-air stadium on its own island out at sea (around x −700, z −1100), in Poké Ball
  colours, with three courts, so up to three Battle Tower groups can battle at once. There's no roof, so Dynamaxed and
  Gigantamaxed Pokémon have room, and Power Spots by the main court let you Dynamax on every court. Battle Tower
  battles now take you there and bring you back to the terminal afterwards. Walk in through the tunnels to watch:
  there are healers, PCs and a terminal by the north entrance. Up from the pier on the north shore there's a little
  village: a Pokémon Centre (healing machines and PCs), a Poké Mart with a Cobble Merchant selling the usual shop,
  cottages, a well and a farm. No wild Pokémon, monsters or wandering trainers spawn on the island.

## v0.1.62

Already playing? Just press Play: the pack updates itself. This one adds a mod, so restart your game after updating.

- **Pokédolls.** Pokeblocks adds collectible Pokémon plush dolls (shiny, animated and gigantic ones too) and Pokémon
  decorations. Look for them in the chests of vanilla structures: villages, temples, shipwrecks, dungeons and more.

## v0.1.61

Already playing? Just press Play: the pack updates itself.

- **Ultra Space wormholes open a short way off,** 8 to 14 blocks from you and a little above the ground, instead of
  right where you're standing.

## v0.1.60

Already playing? Just press Play: the pack updates itself.

- **New: the Weather Report.** Craft one from Paper, a Clock and a Lightning Rod, then right-click it any time for
  the weather, exactly when it changes next (and whether a thunderstorm is coming), the time of day with dawn and dusk,
  and tonight's moon. Handy for the legendaries that only come out in storms, at dawn or dusk, or on a full moon.
  It isn't used up.
- **Every legendary's quest now says how to get it.** Open one in the Legendary tab of the quest book: wild spawns
  (with the weather or time they need), Raid Dens, summon items, and the Legendary Monuments shrines, items and
  places for the rest.

## v0.1.59

Already playing? Just press Play: the pack updates itself.

- **Wild legendaries are much rarer.** The 23 legendaries that spawn in the wild (Kyogre, Groudon, Rayquaza, the
  Tapus, Tornadus, Thundurus, Landorus, Jirachi and the rest) now turn up about a fifth as often. Where and when
  they appear is unchanged, and the Jade Orb still summons Rayquaza.

## v0.1.58

Already playing? Just press Play: the pack updates itself.

- **Ultra Warp Ride rewards now come with high IVs, like the fossils.** Each IV is a random 20 to 31, the same as a
  Max IV or Perfect Fossil, instead of three to six perfect ones depending on the portal's rank.
- **Fewer Ultra Beasts from the Warp Ride.** The chance a reward is an Ultra Beast is about a third of what it was
  (5, 10 and 20 % by portal rank, from 15, 25 and 50 %): roughly 1 ride in 10 instead of 1 in 4. Ultra Space
  wormholes are unchanged.

## v0.1.57

Already playing? Just press Play: the pack updates itself.

- **34 legendaries you couldn't get before are now out there.** Each one's catch quest says where to look, and the
  usual tier locks apply.
  - **Rayquaza is now Champion-only:** it can be caught from Stage 9, and it's the hardest to find (below).
  - **Wild, and rare, in the right place:** Kyogre in deep-ocean thunderstorms, Groudon in sunny badlands, deserts and
    volcanoes, Rayquaza (hard to find: high in the outer End, on End City roofs), Tornadus, Thundurus and Landorus in
    rain, storms and sun, the Tapus on tropical islands and warm seas, Okidogi, Munkidori, Fezandipiti and Ogerpon in
    forests and flower fields, Jirachi on clear full-moon nights, Deoxys in the End, Manaphy and Phione in warm seas,
    Shaymin in flower fields, Diancie by deep amethyst geodes, Volcanion in the Nether, Zeraora in night thunderstorms
    and Zarude in the jungle.
  - **Raid bosses:** Zygarde, Terapagos, Koraidon and Miraidon in ★6 dens (Stage 7), Mewtwo and Necrozma in ★7 dens
    (Stage 8).
  - **Summon items:** a Soul-Heart (Magearna) and a Genesect Drive (Genesect), built in a Create Mechanical Crafter; a
    Poisoned Mochi (Pecharunt), mixed hot from Potato Mochi, a Poisonous Potato and a Fermented Spider Eye; a Beast
    Memory (Type: Null) from the Battle Tower's BP shop. Silvally evolves from Type: Null. Rayquaza also answers a
    **Jade Orb** (Dragon's Breath, a Dragon Head, a Nether Star, an Elytra and emerald blocks) used on an End City
    roof, but only 1 time in 4, and the orb is used up either way.
- **Underground fossils, fixed.** CobbleSafari's special fossils no longer revive legendaries, Ultra Beasts or Paradox
  Pokémon: you get a random ordinary Pokémon instead, still shiny or with its hidden ability if the fossil gave one.
  Max IV and Perfect Fossils now give high IVs (20 to 31 each) instead of six perfect ones, and Shiny Fossils turn up a
  quarter as often.
- **Gym buttons work.** The buttons that call the leader in Radical Gyms' gyms (Blaine's in the Nether, for one) did
  nothing, because the server had command blocks turned off. They're on now.

## v0.1.56

Already playing? Just press Play: the pack updates itself.

- **Clair gives both badges.** Beating Clair (Stage 8) now gives the Kanto Earth Badge, the last one in your Kanto
  Badge Box, and her own Johto Rising Badge, since it's her gym.

## v0.1.55

Already playing? Just press Play: the pack updates itself.

- **Clair gives the Earth Badge.** Beating Clair (Stage 8) handed out her Johto Rising Badge, the odd one out among the
  Kanto badges. It's now the Kanto Earth Badge, and the quest book calls it that too.

## v0.1.54

Already playing? Just press Play: the pack updates itself.

- **Diamond-Tipped Crushing Wheels.** A new Create crushing wheel: send a Crushing Wheel down a belt where Deployers add
  4 diamonds and a Press sets them (the steps are in EMI). A pair of them crushes 50% faster at the same speed, and
  every chance output gets 25 points more (75% becomes 100%): more crushed ore from ore blocks, more flint from gravel,
  and the XP nugget always drops. They cost 12 stress units per RPM instead of 8. A diamond wheel paired with a normal
  one crushes like two normal wheels.

## v0.1.53

Already playing? Just press Play: the pack updates itself.

- **Bug types pollinate.** Put a Bug-type Pokémon in a Pasture Block and the crops, berries and apricorns within 8 blocks
  of it grow about twice as fast (green sparkles show it working). One per pasture is enough; they still pick apricorns
  too. See *Pollinators* in the Pasture Jobs chapter.

## v0.1.52

Already playing? Just press Play: the pack updates itself.

- **Medicinal Brew in a heated mixer works every time.** If the leek reached the basin before the water, the mixer roasted
  it instead (a Cooking Pot recipe that the basin can also cook). That recipe is gone, so the leek waits for its water and
  becomes Klinks 'n' Klangs' Medicinal Brew. Roasted Leeks still come from a furnace, smoker or campfire.

## v0.1.51

Already playing? Just press Play: the pack updates itself.

- **Advanced Netherite:** four tiers above Netherite (Iron, Gold, Emerald and Diamond Netherite), each with tools, armour
  and a block. The armour can keep Piglins and Endermen calm, and the tools have a chance of extra ore, crop and mob drops
  (hold Shift on one to see its perks). The recipes are in EMI.
- **Ultra Space wormholes come at random times, and a bit less often.** After each wormhole, the next one opens somewhere
  between 30 and 90 minutes later (an hour on average), so they no longer bunch up (three opened within half an hour
  once). As before, the wait only counts down while someone who's reached Stage 6 is in the overworld, and the wormhole
  opens next to one of them.
- **One Medicinal Brew on Create.** Create: Cobblemon Integrations' Medicinal Brew mix (no heat) is gone, with the
  medicine mixes that needed it: Klinks 'n' Klangs' brew (in a heated mixer) makes all the same medicines, so nothing is
  lost. Brew you've already made with the old recipe can't be used any more; Medicinal Brew bottles still empty into the
  Klinks 'n' Klangs one.
- **Backpack XP into Liquid Experience.** The XP Pump Upgrade's Experience (from Sophisticated backpacks and storage)
  now mixes into Create: Enchantment Industry's Liquid Experience in a mixer, no heat needed: 100 mB makes 5 mB, the same
  amount of XP. So whichever way you collect it, it can run a Blaze Enchanter or Forger.
- **No more perfect-IV Ultra Beasts.** The Ultra Warp Ride's best portals gave Ultra Beasts six perfect IVs. Now no wild
  Ultra Beast has all six: one of them is rerolled when it appears (Bottle Caps can still perfect it after you catch it).

## v0.1.50

Already playing? Just press Play: the pack updates itself.

- **Better Muffling:** a Muffling Block (4 wool, 4 leather and a note block) turns down sounds around it: pick the sound
  category, volume, range and particular sounds, and Private Mode makes it affect only you. Surround one with gold for the
  Advanced version.
- **Ultra Beasts come from Ultra Space wormholes.** No more wild Ultra Beasts anywhere (the End already went in v0.1.49;
  swamps, deserts, bamboo jungles, peaks and spooky biomes now too). Wormholes now open only next to players who've reached
  Stage 6, and much more often: about every 30 minutes while one of you is in the overworld (it was about every 11 hours,
  next to anyone). Right-click it to step in. CobbleSafari's Ultra Warp Ride still has its own.

## v0.1.49

Already playing? Just press Play: the pack updates itself.

- **No more phantom "max IV" Paradox spawns at the Kanto city gyms.** Six of the city gyms (Pewter, Viridian, Vermilion,
  Celadon, Fuchsia, Cinnabar) were built with Pokémon left inside them: perfect-IV Varoom, Ampharos, Electrode, Iron
  Valiant, Walking Wake and Archaludon, plus a Bulbasaur in each. Each new gym let them loose as wild Pokémon, and the
  Iron Valiant and Walking Wake were announced in chat like real spawns. They're gone from new gyms, and copies in gyms
  that already exist are removed when their area loads.
- **No more wild Ultra Beasts in the End.** They now come from Ultra Space and CobbleSafari's Ultra Warp Ride, plus the rare
  overworld spawns (swamps, bamboo jungles, deserts, peaks and spooky biomes). The End keeps its other Pokémon.
- **No more phantoms.** They don't spawn anywhere, whether or not you sleep. Phantom Membranes still drop from Noibat,
  Noivern and the Dreepy line.
- **Wear an Elytra as an accessory** (Elytra Slot): put it in a back slot in the Curios menu and keep your chestplate on.
  The back slot holds two, so a backpack and an Elytra fit together.

## v0.1.48

Already playing? Just press Play: the pack updates itself.

- **Quest book order fixed.** Stage 3 is back between Stage 2 and Stage 4; v0.1.47 had put it last in Gym Challenge.
- **Type icons in the gym chapters** show their own type when you hover over them, and link to its page. Since v0.1.44 they
  showed the previous stage's type (Stage 3's Grass icon described Electric), and Stage 0's had nothing.
- **Refined Storage works with EMI's + button:** it fills the Crafting Grid and Pattern Grid from your network (Refined
  Storage - EMI Integration).
- **Shiny parents can pass it on.** An egg is shiny 1 in 256 with one shiny parent and 1 in 8 with two (normally 1 in 8192).
  Parents with different original trainers are 4 times likelier again: 1 in 64 and 1 in 2. A shiny Ditto counts.
- **Catch streak milestones in chat:** at 10, 20 and 40 of a species in a row you're told the streak and the shiny odds it
  unlocked. The running streak still shows above your hotbar.

## v0.1.47

Already playing? Just press Play: the pack updates itself.

- **Shiny chains** (Cobblemon Unchained and Cobblemon Counter). Catch the same species in a row and it's more likely to turn
  up shiny for you in the wild, when fishing and at Poké Snacks: 1 in 4096 after 10 catches, 1 in 2048 after 20 and 1 in 1024
  after 40 (normally 1 in 8192). Catching any other species, or another form such as Alolan, starts the streak over; knocking
  Pokémon out doesn't. You get a chat message when a chain brings out a shiny, and only you can catch that one.
- **Counter**, a new item that lists your streaks: craft it from stone, a stone button and redstone, then hover over it. Your
  catch streak also shows above the hotbar from the second catch in a row.
- **Stage 3 in the quest book** now has "The Road to Erika" before the gym, like Brock's: the level cap, where to go, and that
  no key fights stand in the way. The other gyms already have their key fights in line.

## v0.1.46

Already playing? Just press Play: the pack updates itself.

- **Quest book order fixed.** "Stage 0: Boulder Badge" now sits at the top of the Gym Challenge list instead of below
  Stage 9.
- **Nature's Compass** (a player's suggestion). Craft it from a compass, 4 logs and 4 saplings, then right-click with it to
  search for a biome by name and follow the needle. It searches the dimension you're in, so it's handy for the biomes
  listed in the key trainer quests.

## v0.1.45

Already playing? Just press Play: the pack updates itself.

- **The Boulder Badge is back.** A "Stage 0: Boulder Badge" chapter opens the Gym Challenge list: the road to Brock,
  your level cap (15) and where to find him. Its Beat Brock quest is the same one as in Getting Started, so it's
  already done if you've beaten him.

## v0.1.44

Already playing? Just press Play: the pack updates itself.

- **Clearer road to each gym.** Each stage chapter is now named after the badge you're working towards ("Stage 1:
  Cascade Badge" runs from Brock to Misty). The key fights stand in a line before the gym quest, Admin Archer and
  Rival Terry before Misty, and tick off by themselves when you beat them (fights you've already won too). The
  badge, fight and gym quests all say your level cap, like "Level cap on the road to Misty: 21 → 27". Your quest
  progress is unchanged.

## v0.1.43

Already playing? Just press Play: the pack updates itself.

- **Pasture Jobs chapter.** A new chapter in the quest book's Guide explains what pastured Pokémon do for you, and
  which ones: Grass types farm, Fire types keep furnaces burning, Water types fish and water crops, Pokémon with Pickup
  find items, Slowpoke makes it rain and more, plus how to set up a drop-off chest and give a worker a day off.

## v0.1.42

Already playing? Just press Play: the pack updates itself.

- **Key fights are easier to find.** The rival and Team Rocket fights between gyms (Terry, Brendan, May, Archer,
  Ariana, Giovanni) now spawn half as often again. You also get a chat message when yours turns up, like "Rocket
  Admin Archer has arrived to challenge you! (about 40 blocks north-east)". The "Before …" quests now list the biomes
  each one spawns in. They come one at a time, in order. Gym leaders are unchanged.

## v0.1.41

Already playing? Just press Play: the pack updates itself.

- **Wardens go home.** A Warden now digs back down once no player has been near it for a minute. Before, wild
  Pokémon wandering through the deep dark kept it busy, so Wardens never left.

## v0.1.40

Already playing? Just press Play: the pack updates itself.

- **Treasure enchantments in the Advanced Infuser.** Mending, Frost Walker, Soul Speed, Swift Sneak and Wind Burst
  (plus Supplementaries' Stasis and the Bumblezone's Hive Lifeline) can now be picked in the Advanced Enchanting
  Infuser. Curses stay out.
- **Enchant books in the Enchanting Infuser.** The normal infuser takes books now, like the advanced one already did.
- **38 new enchantments (Marshlaw's Custom Enchants).** Vein Miner, Hammer, Tree Chopper, Smelter and Magnet on
  tools and leggings, Lifesteal, Lightning, Poison and Wisdom on swords, Explosive Shot and Venom on bows, Speed and
  Night Vision on armour, and more. Most come from the enchanting table and both infusers; the strongest (Lifesteal,
  Lightning, Explosion and others) only from the Advanced Infuser. All of them can also turn up in chests and
  librarian trades. They go on vanilla tools and armour. Careful: Explosion and Explosive Shot break blocks like TNT.

## v0.1.39

Already playing? Just press Play: the pack updates itself.

- **More accessory slots.** One extra of every accessory slot that has items to wear, in both accessory screens:
  Curios (relics: head, necklace, back, belt, hands, feet, ring, bracelet, charm) and Accessories (Artifacts and
  backpacks: hat, face, necklace, back, hands, belt, shoes). The Mega Bracelet, Z-Ring, Tera Orb, Dynamax Band, badge
  box and Rotom Phone keep their single slot.

## v0.1.38

Already playing? Just press Play: the pack updates itself.

- **Light level and chunk border overlays (More Overlays Updated).** Press F7 to show where mobs can spawn
  (blocks too dark to be safe) and F8 to show chunk borders. If those keys don't work for you, set "Toggle Light
  Overlay" and "Toggle Chunk Boundaries" in Options → Controls.
- **The Bumblezone.** A new dimension full of bees. Throw an Ender Pearl at a bee nest or beehive to get in, and go
  past the bottom or top to get out. It has its own Pokémon (Combee, Cutiefly, flower and bug Pokémon, Unown,
  Beldum, Spiritomb and more), structures to explore, bee armour and the Bee Queen's trades. Careful: take their
  honey and the bees come after you.
- **Transfer Labels.** Sneak-right-click a label onto a block to move items or fluids into or out of the block next
  to it, with filters. Made from a hopper, redstone and a chest (a bucket for fluid labels).
- **Ender Pearls from Pokémon.** Put a Pokémon that knows Teleport (Abra, Ralts, Natu, Elgyem…) in a
  pasture with an Ender Chest and a chest nearby. Every two or three minutes it fetches an Ender Pearl from the Ender
  Chest and puts it in the chest. Teleport has to be one of its four moves, and walkers like Natu and Ralts work more
  steadily than floaty Abra.
- **One kind of sprinkler.** The separate copper Sprinkler from v0.1.33 is gone: any you still have disappears when
  you update. Use the Create Slice & Dice sprinkler instead: pipe water into it to keep farmland wet, or liquid
  fertilizer (mix Tree Fertilizer or Organic Compost with water) to make crops under it grow.

## v0.1.37

Already playing? Just press Play: the pack updates itself.

- **Rare Pokémon a little rarer.** Rare, ultra-rare and Alpha spawns now turn up about a quarter to a third less
  often than Cobblemon's defaults from v0.1.36, but still much more often than before v0.1.36.

## v0.1.36

Already playing? Just press Play: the pack updates itself.

- **Create schematics: Alt + scroll works.** Relics' Active Abilities key used Left Alt too, which took the mouse
  wheel away from Create's schematic tools. It now defaults to J. That only changes the default for new installs: if
  Alt + scroll doesn't switch schematic tools for you, open Options → Controls, search "Active Abilities" and set it
  to J (or press Reset).
- **Rare Pokémon are back to normal odds.** Rare, ultra-rare and Alpha spawns (Ditto, starters and their
  evolutions, Alpha herds and so on) appear as often as Cobblemon intends again: about three to six times more
  often than since v0.1.13.

## v0.1.35

Already playing? Just press Play: the pack updates itself.

- **Much better quest rewards.** Every quest now gives items from its own mod on top of its XP: Create parts for
  Create quests, Oritech materials for Oritech, storage upgrades for storage, Poké Balls, candies, potions and
  evolution stones for Pokémon quests, and so on, scaled to how big the quest is. Bigger quests also pay
  CobbleDollars (500, 2,000 or 5,000), and the gym and stage rewards are doubled.
- **Claim them again.** All rewards are new, so quests you've already finished now have their new rewards waiting.
  Open the quest book to collect them. Your quest progress is unchanged.
- **CobbleSafari.** A Safari Zone, the Sinnoh Underground, Distortion World and Ultra Space adventures with bosses,
  hot-air balloons with loot, egg nests, secret bases and a Rotom Phone with the GTS and Wonder Trade. Legendaries
  still follow the stage locks: Wonder Trade doesn't hand them out, and the GTS's NPC trades for one ask for a
  Pokémon of the same kind.

## v0.1.34

Already playing? Just press Play: the pack updates itself.

- **Charging Station (Charging Gadgets).** Burn coal or other fuel to charge your Building Gadgets and other
  powered items, no power setup needed.

## v0.1.33

Already playing? Just press Play: the pack updates itself.

- **Sprinklers.** Craft one from 4 copper ingots around a water bucket. Fill it with water (up to 4 buckets, by hand
  or through a pipe) and it keeps farmland wet within 4 blocks and makes crops around it grow faster.

## v0.1.32

Already playing? Just press Play: the pack updates itself.

- **More stone generators.** Create Cobblestone's Mechanical Generator can now make granite, diorite, andesite, tuff,
  calcite, dripstone, cobbled deepslate and blackstone, as well as Create's ore stones asurine, crimsite, ochrum,
  veridium and scorchia. Right-click the generator with the stone you want. The ore stones (crush them for zinc,
  iron, gold and copper) generate more slowly and need more power.

## v0.1.31

Already playing? Just press Play: the pack updates itself.

- **Magnum Torches.** Place a Diamond Magnum Torch to stop monsters spawning naturally in a big area around your
  base. Emerald and Amethyst torches do the same for wandering traders and for fish, squid and bats. None of them
  stop Pokémon spawning.

## v0.1.30

Already playing? Just press Play: the pack updates itself.

- **Lapis stays in the enchanting table (Easy Magic).** Your lapis and item stay in the table when you close it, and
  a re-roll button gives you new enchantment offers for a little lapis and XP. Torches and grass no longer block
  bookshelves. Already have an enchanting table? Break it and place it again to switch this on.
- **Pick your enchantment (Enchanting Infuser).** A new table where you choose exactly which enchantment you want and
  pay XP for it, with no luck involved.
- **Friendlier anvils (Easy Anvils).** Items stay in the anvil when you close it, repairing and combining get much
  cheaper the more you do it, renaming is free (and supports colour codes), and you can fix a damaged anvil with an
  iron block.
- **A busier End (Moog's End Structures).** 25 new structures out on the End islands: spires, watchtowers, citadels,
  meteorites, End forests and huge crashed ships. Nobody had been to the End yet, so it has been reset to generate
  with them everywhere. Clair's gym and the Kanto League are still where they were.
- **More enchantment combos (Universal Enchants).** Enchantments work on more gear: Infinity on crossbows, Looting
  and Sharpness on tridents, Sharpness on axes and more. Infinity and Mending now go together, and so do Multishot
  and Piercing.
- **Bone meal on everything (Universal Bone Meal).** Grow sugar cane, cactus, vines, nether wart, coral and other
  plants vanilla bone meal ignores, by hand or from a dispenser.

## v0.1.29

Already playing? Just press Play: the pack updates itself.

- **Waystones are free.** Teleporting between waystones no longer costs experience levels.
- **Waystones are shared.** New waystones (ones you place, and ones in land nobody has explored yet) show up for
  everyone straight away, without each player visiting them first. Waystones you've already found stay as they are.
- **Biodiesel superheats.** Diesel Generators' Biodiesel now superheats a Blaze Burner with a Straw, like Oritech's
  Biofuel and Crafts & Additions' Bioethanol do (20 minutes a bucket). Oritech's Refinery takes it too.
- **Accessories go back where they were.** When you break your grave, accessories like artifacts, relics and your
  backpack now go straight back into their slots instead of into your inventory. Mega Bracelets, Z-Rings, Tera Orbs
  and Dynamax Bands aren't dropped at all when you die: you keep them on.

## v0.1.28

Already playing? Just press Play: the pack updates itself.

- **Better caves in new land (YUNG's Better Caves).** Land nobody has visited yet gets bigger, more varied caves:
  winding cave systems, underground lakes and rivers, flooded caverns, and some deep regions full of lava. Places
  you've already explored don't change, so a cave can stop where new land meets old.
- **Diesel and oil (Create: Diesel Generators).** Pump crude oil with a pumpjack, refine it into diesel and gasoline,
  and burn fuel in compact engines for lots of rotational power. Oil is under deserts, savannas, badlands, plains and
  oceans (use the Oil Scanner to find a good spot), and that works in land you've already explored too.
- **Oritech and Diesel Generators share oil.** Either mod's crude oil now works in either mod's refinery and in
  Oritech's Fuel Generator. Their diesel and biodiesel already worked in both.
- **Ultimine for berries and apricorns.** Hold the Ultimine key (` by default) and right-click a ripe berry bush or
  apricorn to pick the whole patch at once.
- **Handy commands (FTB Essentials).** `/sethome` and `/home` (up to 3 homes), `/tpa <name>` to ask to teleport to a
  friend, `/back` to return to where you died or last teleported from, `/spawn`, and `/rtp` for a random spot within
  2,500 blocks of spawn. Teleports take 3 seconds to charge. Also `/enderchest`, `/crafting`, `/trashcan`, `/hat`,
  `/nick` and a few more.
- **Create Utilities.** Void Motors send rotation to another Void Motor anywhere, Void Chests and Void Tanks share
  items and fluids across any distance, and the Gearcube splits rotation in every direction.

## v0.1.27

Already playing? Just press Play: the pack updates itself.

New Create add-ons:

- **Create: Connected.** Handy blocks Create is missing: clutches, extra gearboxes, a kinetic battery that stores
  rotation, inventory bridges and more.
- **Create Cobblestone.** A cobblestone generator block powered by rotation, so drills don't wear out your
  generator frames.
- **Create: Enchantment Industry.** Automatic enchanting, and experience you can pipe around as a liquid.
- **Create: Central Kitchen.** More ways to automate Farmer's Delight cooking with Create.
- **Create: Interiors.** Chairs, sofas and other furniture to sit on and decorate with.
- **Create: Cobblemon Integrations.** Catch a Slugma or Magcargo in an empty Blaze Burner and it heats your machines.
  It also adds Create production lines for Poké Balls, medicine, battle items, mochi and vitamins. The Master Ball
  still only comes from the Champion.

## v0.1.26

Already playing? Just press Play: the pack updates itself.

- **No more getting stuck on a wall of code.** Sometimes Microsoft's sign-in service has a hiccup when you join, and
  the game showed its whole error web page, pushing the Back button off the screen. Now you get a short message and
  the Back button stays where you can click it. Wait a few seconds and join again.

## v0.1.25

Already playing? Just press Play: the pack updates itself.

- **Less ocean in new land.** Land nobody has visited yet now has about a sixth less ocean (just over half the map
  instead of nearly two thirds), so there are bigger continents and shorter crossings. Places you've already been don't
  change, so where new land meets old the coastline can end in a cliff or a straight edge.
- **Map leads to water?** A gym nobody has reached yet may now be somewhere else. Type `/gymmap` for a fresh map.

## v0.1.24

Already playing? Just press Play: the pack updates itself.

- **Cooking (Farmer's Delight).** More than bread: a cooking pot and skillet for your campfire or stove, a cutting
  board and knives, and new crops (cabbage, tomatoes, onions, rice). Meals fill you up for longer, and the best ones
  heal you over time (Comfort) or stop your hunger draining (Nourishment). EMI shows every recipe.
- **Seeds in the shop.** The Poké Mart has a new Seeds tab with cabbage seeds, tomato seeds, onions and rice
  (500 each). Wild patches of them only grow in land nobody has visited yet, and village, shipwreck and mineshaft
  chests have some too.
- **Create in the kitchen (Create Slice & Dice).** A Slicer holding a knife cuts ingredients off a belt or depot,
  every cooking-pot meal can be made in a heated Mixer, and Sprinklers can water crops or bonemeal them with liquid
  fertilizer.
- **Cobblemon's Campfire Pot on a stove.** Put your Campfire Pot on a Farmer's Delight stove to cook on it, and plant
  berries in rich soil.

## v0.1.23

Already playing? Just press Play: the pack updates itself.

- **Eggs show what's inside.** The red "unable to read egg data" warning is gone: an egg's tooltip now shows its
  nature, IVs and the rest (Cobbreeding's egg encryption is off). Right-click an egg you already have once to unlock
  its details.

## v0.1.22

Already playing? Just press Play: the pack updates itself.

- **Poké Balls come from shops and Create.** The crafting-table recipes are gone: buy balls with CobbleDollars, or build
  them with Create (apricorns make the lids). The Origin Ball's crafting recipe is gone too.
- **One of each metal.** Where two mods added the same material (electrum, silicon, zinc sheets, copper nuggets),
  every recipe now makes and accepts one version, and EMI shows just that one (Almost Unified).
- **Recipe clashes.** If two recipes share the same crafting pattern, a button next to the result lets you pick which
  one you get (Polymorph).

## v0.1.21

Already playing? Just press Play: the pack updates itself.

- **Death waypoints.** The minimap now marks where you died, so you can find your grave. This is on for new installs;
  if you already play, press **Y** for the minimap settings, open the waypoint settings and turn **Deathpoints** on.

## v0.1.20

Already playing? Just press Play: the pack updates itself.

- **Mythic Upgrades armour in the quest book.** The Armor chapter now has the eight gem sets (ametrine, aquamarine,
  citrine, jade, peridot, ruby, sapphire, topaz) at the bottom, under their own banner.
- **Vein mining (FTB Ultimine).** Hold ` (the key left of 1, change it in Controls) while mining to break a whole
  ore vein or tree at once.
- **Rotten flesh into leather.** Cook rotten flesh in a furnace, smoker or on a campfire to get leather (one for one).

## v0.1.19

Already playing? Just press Play: the pack updates itself.

- **Fixed a server crash when you beat a trainer.** Winning against a Radical Red trainer (gym leaders included)
  could crash the server because of a bug in Legendary Monuments' NPC reward scripts. Legendary Monuments' NPCs
  (Archie, Maxie, Zinnia, Mustard and the dojo trainers) still give their rewards.
- **City gym leaders fixed.** The Kanto city gyms (Cobblemon Cities) could end up with two leaders, or the city's own
  leader instead of the Radical Red one, if you walked past before going in. Now each city gym gets its Radical Red
  leader, and any extra copies are cleared the next time the gym loads.
- **A few more Alphas.** Alpha herds turn up twice as often as in v0.1.13 (still a third of Cobblemon's default);
  other rare spawns are unchanged.

## v0.1.18

Already playing? Just press Play: the pack updates itself.

- **Type icons in the quest book work now.** Hovering one shows what the type is strong and weak against (that
  didn't show up in v0.1.15), and clicking it opens the type's Bulbapedia page.

## v0.1.17

Already playing? Just press Play: the pack updates itself.

- **Pokémon drops in EMI.** A new tab in EMI lists what every Pokémon drops, with the chances: press **R** on an
  item to see which Pokémon drop it, or **U** on a Pokémon to see its drops. Your Pokédex also gets a spawn tab that
  shows where a Pokémon lives once you've encountered it (Just Enough Cobblemon).
- **Creepers don't blow up your builds.** Their explosions still hurt, but no longer break blocks. TNT still does.

## v0.1.16

Already playing? Just press Play: the pack updates itself.

- **Hisuian Growlithe shows up.** It had no model (Complete Cobblemon Collection ships it without the file that
  poses it); now it stands, looks around and walks.

## v0.1.15

Already playing? Just press Play: the pack updates itself.

- **Type matchups in the quest book.** Hover over a type icon (the row in Getting Started, or the gym type in each
  gym chapter) to see what that type is strong and weak against, attacking and defending.

## v0.1.14

Already playing? Just press Play: the pack updates itself.

- **Quest book fixes.** "Tools & Weapons", "Home & Building", "Mods & Gear" and a few quest titles no longer show
  "Invalid formatting!". The Master Balls quest now opens once you're Champion (holding one earlier no longer
  completes it) and rewards one Master Ball instead of four.

## v0.1.13

Already playing? Just press Play: the pack updates itself.

- **Rare Pokémon are rarer.** Rare, ultra-rare and Alpha spawns (Ditto, starters and their evolutions, Alpha herds
  and more) turn up about a quarter as often in the wild. Fishing and Poké Snacks are unchanged.
- **No Master Balls from loot balls.** The Master Loot Ball no longer gives Master Balls; the rest of its loot is the same.

## v0.1.12

Nothing to do: just press Play as usual.

- **Discord link:** the server can now share its chat with our Discord: messages both ways, plus joins, deaths and
  advancements. It's all on the server, so there's nothing to install.

## v0.1.11

Already playing? Just press Play: the pack updates itself. Quests from before v0.1.10 keep their progress; quests
in v0.1.10's new chapters may need ticking off again.

- **The quest book works again.** Since v0.1.10 every quest and chapter showed up untitled, and about half of the
  new quests lost their links and their place in the book on every server start. Names, text and links are back.
- **One map to Brock.** New players got two maps to the first gym; now it's one.
- **Right-click harvesting:** right-click a grown crop to pick it; it replants itself.

## v0.1.10

Already playing? Just press Play: the pack updates itself. Your quest progress carries over.

- **A new quest book.** Every chapter is now a map around one big quest, with banners and art:
  - **Guide:** Getting Started, Evolution (every stone and held item), Poké Balls (which balls each gym unlocks),
    Battle Gimmicks (Mega, Z-Moves, Tera, Dynamax), Training (candy, vitamins, mints, Bottle Caps, TMs), Raid Dens
    and Gotta Find 'Em All (Pokédex milestones, fossils, fishing).
  - **Legends:** a catch checklist for every legendary, mythical, Ultra Beast and Paradox Pokémon, with their
    models as icons.
  - **Gym Challenge:** each stage's quests around its badge, with up-to-date directions to every gym.
  - **Mods & Gear:** Tools & Weapons, Armor, Artifacts, Relics, Storage, Home & Building, Create and Oritech.
  - 21 quests that showed no title or text (the Welcome quest among them) have their text back.
- **Graves:** when you die, your items wait in a grave where you fell.

## v0.1.9

Nothing changes in game: just press Play as usual.

- For whoever runs the server: the server starter also works on hosts that start NeoForge themselves (PebbleHost):
  add `-javaagent:campfiremons-server.jar` to the host's startup flags, and it pulls the latest pack before every
  start.

## v0.1.8

Already playing? Just press Play: the pack updates itself.

- Much quieter chat: only legendaries, mythicals, Ultra Beasts and Paradox Pokémon are announced when they spawn,
  and nothing is announced when it despawns or faints. Catches still are: everyone sees when someone catches a
  legendary, a shiny, an ultra-rare, an Alpha and so on (or hatches or revives one). Spawn rates haven't changed:
  they were always Cobblemon's normal ones.

## v0.1.7

Nothing changes in game: just press Play as usual.

- For whoever runs the server: **Chunky** is on the server now, to generate the land around spawn ahead of time so
  exploring doesn't lag. In the console: `chunky spawn`, `chunky radius 3000`, `chunky start` (`chunky progress`
  to check, `chunky continue` after a restart). Best run while nobody's on.

## v0.1.6

Already playing? Just press Play: the pack updates itself.

- The Kanto cities' gym leaders are now the Radical Red ones: talk to Brock in Pewter (or any city gym leader) and
  you're straight into the badge challenge, with no second Brock appearing next to him. Cities you've already
  visited get the change the next time you go there.

## v0.1.5

Already playing? Just press Play: the pack updates itself. This update asks once about an optional download (the
Pokémon music, below). New cities only show up in parts of the world you haven't explored yet.

**Out in the world**
- **Kanto cities:** Pallet, Viridian, Pewter, Cerulean, Vermilion, Lavender, Celadon, Saffron, Fuchsia, Cinnabar and
  the Indigo Plateau, with landmark buildings, shops, trainers and townsfolk.
- Talk to a city's gym leader to challenge them. It's the same badge battle as at the Radical Red gyms, so you can
  win each badge at whichever gym you find first. The city's Kanto advancements tick off with your badges.
- Fixed the Pokémon towns from v0.1.4: their Pokécenters and Pokémarts no longer turn up on their own outside a town,
  towns no longer generate twice, and a Lentimas chest has its loot again.

**Sounds**
- Pokémon battle themes for wild, trainer and PvP battles, the games' cries, and Pokémon jingles for advancements and
  level-ups (CobbleSounds).
- Pokémon music for every biome, the title screen, the Nether and the End. It's a 418 MB download, so the updater
  asks first: leave **CobbleSounds Soundtrack** ticked to get it, or untick it to keep Minecraft's music.

**Looks**
- About 200 Pokémon have new idle, walking and attack animations (CobbleMotion), and walk at speeds that
  match. Wigglytuff can now fly and Togepi can ride on your shoulder.
- Villagers look like people from the Pokémon games, Nurse Joy included (CobbleFolk).
- **Distant Horizons** draws terrain far past your render distance. On a weaker PC, turn it down or off with its
  button in **Options → Video Settings**.

If you already play, turn on the **CobbleSounds** packs, **CobbleFolk Skin Pack** and **Cobblemotion** in
**Options → Resource Packs** (new installs get them on automatically).

## v0.1.4

Already playing? Just press Play: the pack updates itself. A few things below only show up in a **new world**.

**Getting around**
- New worlds start you in **Pallet Town**, and that's where you come back to without a bed.
- **Gym maps:** you get a map to your next gym when you first join and after every gym win, with the distance and
  direction in chat. Lost it? Type `/gymmap`.
- **Brock's gym** (Pewter) now generates far more often and in any land biome, so the first gym is usually a short
  trip away.
- **Waystones** for fast travel between the ones you've found, and **Ping Wheel** to mark a spot or a Pokémon for
  your friends.

**Out in the world**
- Seven **Pokémon towns** (Pallet, Lavender, Cherrygrove, Pacifidlog, Twinleaf, Floaroma, Lentimas) with their own
  Pokécenters, Pokémarts and Pokémon.
- Pokémon in a pasture now produce items (wool, eggs and more), and wild Pokémon show whether you've already caught
  their species.
- Your PC has 60 boxes (new PCs).

**Storage and sorting**
- Sorting now comes from the Sophisticated mods: search, sort and transfer buttons on every chest and your own
  inventory, and the Sophisticated sort key. Inventory Profiles Next is gone.
- **Sophisticated Storage**: tiered chests, barrels and shulker boxes with upgrades, also on minecarts, boats and
  Create contraptions (backpacks too). New keys can highlight nearby chests that hold an item and deposit into or
  restock from them.

**Looks and performance**
- **Faithful 32x** replaces Stay True, plus connected glass and a matching AppleSkin overlay.
- Gym stage-ups and stage finds now show as a big Cobblemon-styled banner.
- Faster loading and rendering (ModernFix, ImmediatelyFast), and the server is protected from a few crash and
  disconnect bugs.
- Fixed crashes when some Pokémon (Lucario and about 50 others) played certain animations.

If you already play, update your resource packs in **Options → Resource Packs**: Stay True is gone, so turn on
**Faithful 32x**, **FFC Default Glass**, **Faithful 32x AppleSkin** (confirm the "incompatible" prompt) and
**Cobblemon Advancement Plaques**, keeping them below Better Leaves. Check **Options → Controls → Key Binds**
(search "sophisticated") for the new sorting and storage keys.

## v0.1.3

Nothing changes in game: just press Play as usual.

- For whoever runs the server: the server starter now works on hosts that only let you choose the server jar. Set
  it to `campfiremons-server.jar` (Java 21); on every start it installs NeoForge if needed, pulls the latest pack and
  starts the server. `start.sh` still works on hosts that take a startup command.

## v0.1.2

Already playing? Just press Play: the pack updates itself.

- Structures no longer pile up on top of each other. Most surface structures now share one layout, with at least
  about 175 blocks between neighbours, and there are fewer of them in crowded biomes like deserts and oceans.
  Pokécenters, PokéStops and Poké Labs are spaced out the same way. Areas you've already explored keep theirs.
- Brock's, Lt. Surge's, Erika's, Sabrina's and Koga's gyms can now generate in Terralith's biomes too, so they're
  usually closer.
- Tom's Simple Storage: connect your chests to a terminal and reach everything from one screen (it works on Create
  contraptions too), with Cobblemon-style textures.
- New resource packs: Stay True (a refreshed take on the vanilla textures) and Cobblemon Pasture Enhanced (see at a
  glance when a pasture has an egg). New installs get them on automatically; if you already play, turn on Stay True,
  Cobblemon Pasture Enhanced and Tom's Cobblemoned in **Options → Resource Packs**.
- Inventory Profiles Next's extra buttons no longer cover other parts of the screen.

## v0.1.1

Already playing? Just press Play: the pack updates itself.

- Pokécenters and PokéStops out in the world, with a healing machine and a PC. Rare Poké Labs have extra loot
  (including stage finds).
- Sophisticated Backpacks, with Cobblemon upgrades: open your PC, heal your party (on a cooldown) or cook on the go.
- Pokémon show as icons on the minimap.
- Structures are spread out: about half as many on the surface, and a quarter as many When Dungeons Arise
  dungeons. Areas you've already explored keep theirs.
- Terralith's welcome message is gone.

## v0.1.0

First release for the group.

- Cobblemon Official Modpack 1.8.4 base on NeoForge 21.1.264, plus our additions (DESIGN.md §5).
- Radical Red gym run through Radical Cobblemon Trainers: beating each gym leader grants the next stage, and the
  level cap follows your next key fight.
- Legendary tiers unlock by stage (sub-legends S5, Ultra Beasts and Paradox S6, mythicals and box legends S7).
- Power items are stage finds in structure chests, rolled per player. Balls, Bottle Caps, TMs/TRs and Cobblenav
  are use-locked by stage.
- Raid Dens open by star tier, the Battle Tower at Stage 4, Ultra Space at Stage 6. Breeding is open from the start.
- Quest book with one chapter per stage.
- Vanilla passive mobs removed (frogs and bees stay); defeated Pokémon drop their materials instead.
- Every Pokémon has a model (Complete Cobblemon Collection), and all 1,559 trainers have their own skin.
- Shaders (Complementary Reimagined) and the mods' extra texture packs are on by default.
- Quality of life: Mouse Tweaks, Jade, Controlling, Inventory Profiles Next (sort key) and Zume (zoom).

Install with Prism: see the [README](https://github.com/eXabyte-hub/campfiremons#installing).
