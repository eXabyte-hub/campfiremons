// No wild spawns in the Battle Stadium (asked for on 2026-12-01). The stadium (tools/gen_battle_stadium.py, placed with
// /place template campfiremons:battle_stadium) is open to the sky so Dynamaxed Pokémon fit, on its own island, which
// also makes its grass a place for wild Pokémon and, at night, monsters to spawn on its courts. Natural spawns on the
// island are cancelled: Cobblemon's spawner through its ENTITY_SPAWN event, here (so Battle Tower boss Pokémon and
// anything sent out still appear), and vanilla mobs through checkSpawn in server_scripts/campfiremons/battle_stadium.js,
// which also turns wandering RCT trainers away and fills in the island under the water once it's placed.
//
// This is a startup script so the Cobblemon subscription is made once per game, not again on every /reload, and so it
// can set global.inBattleStadium and global.battleStadiums for the server script.

// The corner each stadium was placed at (the /place template position), in the overworld.
const STADIUM_CORNERS = [[-772, 61, -1200]]   // the live server's, its middle out in the ocean at x -700, z -1099 (chosen 2026-12-01)

// The template's shape (tools/gen_battle_stadium.py, which checks these match): its size, the stadium's middle (CX, CZ)
// and the island round it, an oval with semi-axes in the ratio FA:FB (26:28) out to the furthest the shore reaches
// (SHORE_MAX). The terminal tells the server script a stadium has been placed.
const STADIUM_W = 145, STADIUM_L = 180
const STADIUM_MID_X = 72, STADIUM_MID_Z = 101
const STADIUM_SEMI_X = 82, STADIUM_SEMI_Z = 82 * 28 / 26
const STADIUM_HEIGHT = 40   // the template is 32 tall; a little more for anything spawning over the ball
const STADIUM_TERMINAL_X = 72, STADIUM_TERMINAL_Y = 7, STADIUM_TERMINAL_Z = 78

global.battleStadiums = {
  corners: STADIUM_CORNERS, w: STADIUM_W, l: STADIUM_L, height: STADIUM_HEIGHT,
  midX: STADIUM_MID_X, midZ: STADIUM_MID_Z, semiX: STADIUM_SEMI_X, semiZ: STADIUM_SEMI_Z,
  terminal: [STADIUM_TERMINAL_X, STADIUM_TERMINAL_Y, STADIUM_TERMINAL_Z]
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

// The one-argument subscribe (a Consumer, normal priority): with a Priority, Rhino can't choose Consumer or Function1.
// This runs inside Cobblemon's spawner, in a player's tick: anything it throws lands there, and Neruina kicks the player
// (it did, on 2026-12-01, when this called level.dimension(): KubeJS shadows that method with its own `dimension`
// property, the level's id). So it reads the property, and it never lets anything out.
$StadiumCobblemonEvents.ENTITY_SPAWN.subscribe(event => {
  try {
    let pos = event.getSpawnablePosition()
    let p = pos.getPosition()
    if (global.inBattleStadium(pos.getWorld().dimension, p.x, p.y, p.z)) event.cancel()
  } catch (e) {
    console.error('[campfiremons] battle stadium spawn check failed: ' + e)
  }
})
