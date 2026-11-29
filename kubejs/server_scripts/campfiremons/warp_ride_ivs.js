// Ultra Warp Ride rewards get high but random IVs, like the Max IV and Perfect Fossils (asked for on 2026-11-29).
// CobbleSafari gives every Warp Ride reward a fixed number of perfect IVs by portal rank (rewards.ivPerfectCount
// [3, 4, 5, 6] in its ultra_warp_ride/difficulty.json), so most rewards came with four or five 31s. Now each IV of a
// reward becomes a random 20 to 31 (fossils.js's range) as it joins the world. The ride tags its reward entity
// `cobblesafari_sub_encounter` before adding it (SubDungeonEncounter.spawnReward), which is how it's told apart from
// other wild Pokémon; its log line ("... has N perfect IVs") is written afterwards, so it shows the rerolled count.
// Its other odds (shiny, hidden ability, Ultra Beast reward pool, bonus moves) are left as they are.
//
// Rewards handed out before this rule: the nine from the night of 2026-11-28 get the same reroll once, when whoever
// holds one next logs in (a tag in the Pokémon's own data stops it happening again). A Pokémon's UUID stays the same
// through evolution and trades, and nothing else shares it.

const $WarpIvCobblemon = Java.loadClass('com.cobblemon.mod.common.Cobblemon')
const $WarpIvStats = Java.loadClass('com.cobblemon.mod.common.api.pokemon.stats.Stats')

const WARP_IV_MIN = 20
const WARP_IV_STATS = ['HP', 'ATTACK', 'DEFENCE', 'SPECIAL_ATTACK', 'SPECIAL_DEFENCE', 'SPEED']
const WARP_REWARD_TAG = 'cobblesafari_sub_encounter'
const WARP_REROLLED_TAG = 'campfiremonsIvsRerolled'

const WARP_REROLL_ONCE = [
  '546c51ca-3b45-43cd-b392-e686f9c90932', // Lv 80 Hawlucha
  '4b260bc2-0c51-4f53-acf4-4219af6b4e8f', // Lv 85 Celesteela
  '08448185-663b-42a7-adca-8f3ae76c60c2', // Lv 80 Garchomp
  '9a01ff4b-eaa8-46be-967d-f5a2c6cf1316', // Lv 75 Galvantula
  '1e85a821-20a8-4694-a74f-c937ebb25bb1', // Lv 79 Jumpluff
  'd5c40c13-16f2-4b9f-b527-3e9039c08681', // Lv 79 Buzzwole
  'ea233afe-0077-4986-b022-6221f651781e', // Lv 80 Shiftry (shiny)
  '95c7a64e-349f-4a20-a6ae-5a2fbd0695ad', // Lv 75 Garganacl
  '7dd3d5e1-4df2-41e0-a41c-6aa0ff226c03', // Lv 80 Klinklang
]

// Every IV to a random WARP_IV_MIN..31; returns 'before -> after'.
function rollWarpRideIvs(pokemon) {
  let stats = WARP_IV_STATS.map(name => $WarpIvStats[name])
  let before = stats.map(stat => pokemon.getIvs().get(stat)).join('/')
  stats.forEach(stat => pokemon.setIV(stat, WARP_IV_MIN + Math.floor(Math.random() * (32 - WARP_IV_MIN))))
  return `${before} -> ${stats.map(stat => pokemon.getIvs().get(stat)).join('/')}`
}

// The spawned event also fires when a saved entity loads back in with its chunk; a second tag makes it one roll each.
EntityEvents.spawned('cobblemon:pokemon', event => {
  let entity = event.entity
  let tags = entity.getTags()
  if (!tags.contains(WARP_REWARD_TAG) || tags.contains(WARP_REROLLED_TAG)) return
  let pokemon = entity.getPokemon()
  if (!pokemon || !pokemon.isWild()) return
  entity.addTag(WARP_REROLLED_TAG)
  console.info(`[campfiremons] Warp Ride ${pokemon.species.name} IVs ${rollWarpRideIvs(pokemon)}`)
})

// What was rerolled for this player, as descriptions.
function rerollEarlierWarpRewards(player) {
  let storage = $WarpIvCobblemon.INSTANCE.storage
  let done = []
  ;[storage.getParty(player), storage.getPC(player)].forEach(store => {
    store.forEach(pokemon => {
      if (WARP_REROLL_ONCE.indexOf(String(pokemon.getUuid())) < 0) return
      let data = pokemon.getPersistentData()
      if (data.getBoolean(WARP_REROLLED_TAG)) return
      data.putBoolean(WARP_REROLLED_TAG, true)
      done.push(`${pokemon.species.name} ${pokemon.getUuid()}: ${rollWarpRideIvs(pokemon)}`)
    })
  })
  return done
}

PlayerEvents.loggedIn(event => {
  rerollEarlierWarpRewards(event.player).forEach(what => console.info(`[campfiremons] rerolled IVs of ${what} for ${event.player.username}`))
})
