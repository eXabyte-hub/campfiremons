// No wild spawns in the Battle Stadium (asked for on 2026-12-01). The stadium (tools/gen_battle_stadium.py, placed with
// /place template campfiremons:battle_stadium) is open to the sky so Dynamaxed Pokémon fit, which also makes its grass
// field a place for wild Pokémon and, at night, monsters to spawn on its courts. Natural spawns inside its oval are
// cancelled: Cobblemon's spawner through its ENTITY_SPAWN event, here (so Battle Tower boss Pokémon and anything sent
// out still appear), and vanilla mobs through checkSpawn in server_scripts/campfiremons/battle_stadium.js, which also
// builds the support pillars under a newly placed stadium.
//
// This is a startup script so the Cobblemon subscription is made once per game, not again on every /reload, and so it
// can set global.inBattleStadium and global.battleStadiums for the server script.

// The corner each stadium was placed at (the /place template position), in the overworld.
const STADIUM_CORNERS = []

// The template's shape (tools/gen_battle_stadium.py): an oval round (+CX, +CZ) from the corner, with semi-axes in the
// ratio FA:FB, out to the edge of the deck (DECK_RING)
const STADIUM_MID_X = 43, STADIUM_MID_Z = 45
const STADIUM_SEMI_X = 42.5, STADIUM_SEMI_Z = 42.5 * 28 / 26
const STADIUM_HEIGHT = 40   // the template is 32 tall; a little more for anything spawning over the ball

global.battleStadiums = {
  corners: STADIUM_CORNERS, midX: STADIUM_MID_X, midZ: STADIUM_MID_Z, semiX: STADIUM_SEMI_X, semiZ: STADIUM_SEMI_Z
}

global.inBattleStadium = (dimension, x, y, z) => {
  if (String(dimension) != 'minecraft:overworld') return false
  return STADIUM_CORNERS.some(([cx, cy, cz]) => {
    if (y < cy || y > cy + STADIUM_HEIGHT) return false
    let dx = (x - cx - STADIUM_MID_X) / STADIUM_SEMI_X, dz = (z - cz - STADIUM_MID_Z) / STADIUM_SEMI_Z
    return dx * dx + dz * dz <= 1
  })
}

const $StadiumCobblemonEvents = Java.loadClass('com.cobblemon.mod.common.api.events.CobblemonEvents')

// The one-argument subscribe (a Consumer, normal priority): with a Priority, Rhino can't choose Consumer or Function1
$StadiumCobblemonEvents.ENTITY_SPAWN.subscribe(event => {
  let pos = event.getSpawnablePosition()
  let p = pos.getPosition()
  if (global.inBattleStadium(pos.getWorld().dimension().location(), p.x, p.y, p.z)) event.cancel()
})
