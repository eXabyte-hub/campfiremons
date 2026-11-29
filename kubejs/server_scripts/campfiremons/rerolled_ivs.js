// Pokémon whose IVs the server rerolls, by UUID (asked for on 2026-11-29): nine Ultra Warp Ride rewards from the night
// of 2026-11-28, each with four or five perfect IVs (the ride gives a fixed number of 31s by portal rank). Each IV
// becomes a random 20 to 31, the same range fossils.js gives Max IV and Perfect Fossils, so they stay strong but aren't
// near-perfect. It happens once, when whoever holds one next logs in: a tag in the Pokémon's own data stops it
// happening again. A Pokémon's UUID stays the same through evolution and trades, and nothing else shares it.

const $RerollCobblemon = Java.loadClass('com.cobblemon.mod.common.Cobblemon')
const $RerollStats = Java.loadClass('com.cobblemon.mod.common.api.pokemon.stats.Stats')

const REROLL_IV_MIN = 20
const REROLL_IV_STATS = ['HP', 'ATTACK', 'DEFENCE', 'SPECIAL_ATTACK', 'SPECIAL_DEFENCE', 'SPEED']
const REROLL_TAG = 'campfiremonsIvsRerolled'

const REROLLED_POKEMON = [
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

// What was rerolled for this player, as descriptions.
function rerollListedIvs(player) {
  let storage = $RerollCobblemon.INSTANCE.storage
  let stats = REROLL_IV_STATS.map(name => $RerollStats[name])
  let done = []
  ;[storage.getParty(player), storage.getPC(player)].forEach(store => {
    store.forEach(pokemon => {
      if (REROLLED_POKEMON.indexOf(String(pokemon.getUuid())) < 0) return
      let data = pokemon.getPersistentData()
      if (data.getBoolean(REROLL_TAG)) return
      let before = stats.map(stat => pokemon.getIvs().get(stat)).join('/')
      data.putBoolean(REROLL_TAG, true)
      stats.forEach(stat => pokemon.setIV(stat, REROLL_IV_MIN + Math.floor(Math.random() * (32 - REROLL_IV_MIN))))
      let after = stats.map(stat => pokemon.getIvs().get(stat)).join('/')
      done.push(`${pokemon.species.name} ${pokemon.getUuid()}: ${before} -> ${after}`)
    })
  })
  return done
}

PlayerEvents.loggedIn(event => {
  rerollListedIvs(event.player).forEach(what => console.info(`[campfiremons] rerolled IVs of ${what} for ${event.player.username}`))
})
