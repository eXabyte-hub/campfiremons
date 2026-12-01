// The Battle Stadium, server side (startup_scripts/campfiremons/battle_stadium.js holds where the stadiums are and stops
// Cobblemon's wild spawns in them):
//  - no vanilla mobs spawn naturally inside one;
//  - no wandering RCT trainers either: RCT adds its trainers straight to the world, so they're cancelled as they join,
//    and any that walk in are sent off (every 30 s) unless they're in a battle. Trainers placed for good (gyms) are
//    left alone, and the Battle Tower's own trainers are a different entity.
//  - once a stadium has been placed out in the sea, quartz pillars go down from under its deck to the sea bed. The
//    template can't hold them, since the depth varies; each stadium gets them once (server persistentData).

EntityEvents.checkSpawn(event => {
  let type = String(event.type)
  if (type != 'NATURAL' && type != 'CHUNK_GENERATION') return
  if (global.inBattleStadium(event.level.dimension, event.x, event.y, event.z)) event.cancel()
})

const $StadiumTrainerMob = Java.loadClass('com.gitlab.srcmc.rctmod.world.entities.TrainerMob')
const $StadiumAABB = Java.loadClass('net.minecraft.world.phys.AABB')

function stadiumUnwantedTrainer(trainer) {
  return !trainer.isPersistenceRequired() && !trainer.isInBattle()
}

EntityEvents.spawned('rctmod:trainer', event => {
  let t = event.entity
  if (stadiumUnwantedTrainer(t) && global.inBattleStadium(event.level.dimension, t.x, t.y, t.z)) event.cancel()
})

function sendOffStadiumTrainers(level, corner) {
  let s = global.battleStadiums
  let [cx, cy, cz] = corner
  let box = new $StadiumAABB(cx + s.midX - s.semiX, cy, cz + s.midZ - s.semiZ, cx + s.midX + s.semiX, cy + 40, cz + s.midZ + s.semiZ)
  level.getEntitiesOfClass($StadiumTrainerMob, box).forEach(t => {
    if (stadiumUnwantedTrainer(t) && global.inBattleStadium(level.dimension, t.x, t.y, t.z)) t.discard()
  })
}

const STADIUM_PILLARS = 36          // round the deck, under its outer edge
const STADIUM_PILLAR_IN = 1.5       // how far in from the deck's edge
const STADIUM_PILLAR_MAX_DEPTH = 96
const STADIUM_TERMINAL = [43, 2, 22] // the Battle Tower terminal by the north tunnel, relative to the corner

function stadiumPillarsKey(corner) {
  return 'campfiremonsStadiumPillars_' + corner.join('_')
}

// Blocks a pillar goes down through: water, air, and what grows in water
function stadiumPillarPassesThrough(block) {
  let id = String(block.id)
  return id == 'minecraft:water' || id == 'minecraft:air' || id == 'minecraft:cave_air' || id == 'minecraft:seagrass' ||
    id == 'minecraft:tall_seagrass' || id == 'minecraft:kelp' || id == 'minecraft:kelp_plant' || id == 'minecraft:bubble_column'
}

function buildStadiumPillars(server, corner) {
  let level = server.overworld()
  let [cx, cy, cz] = corner
  let s = global.battleStadiums
  let placed = 0, deepest = 0
  for (let i = 0; i < STADIUM_PILLARS; i++) {
    let t = 2 * Math.PI * i / STADIUM_PILLARS
    let x = Math.round(cx + s.midX + (s.semiX - STADIUM_PILLAR_IN) * Math.cos(t))
    let z = Math.round(cz + s.midZ + (s.semiZ - STADIUM_PILLAR_IN) * Math.sin(t))
    let depth = 0
    for (let y = cy - 1; y > cy - 1 - STADIUM_PILLAR_MAX_DEPTH; y--) {
      let block = level.getBlock(x, y, z)
      if (!stadiumPillarPassesThrough(block)) break
      block.set('minecraft:quartz_pillar')
      depth++
    }
    if (depth) placed++
    deepest = Math.max(deepest, depth)
  }
  server.persistentData.putBoolean(stadiumPillarsKey(corner), true)
  console.info(`[campfiremons] battle stadium at ${corner.join(' ')}: ${placed} support pillars, the deepest ${deepest} blocks`)
}

// Every 30 s, for each stadium whose middle is loaded: trainers sent off, and the pillars built if they aren't yet. A
// stadium is there once its terminal is (and its chunk is loaded), so the pillars go in soon after
// the /place template, and never before.
ServerEvents.tick(event => {
  let server = event.server
  if (server.tickCount % 600 != 0) return
  let level = server.overworld()
  global.battleStadiums.corners.forEach(corner => {
    let [x, y, z] = STADIUM_TERMINAL.map((d, i) => d + corner[i])
    if (!level.isLoaded(new BlockPos(x, y, z))) return
    sendOffStadiumTrainers(level, corner)
    if (server.persistentData.getBoolean(stadiumPillarsKey(corner))) return
    if (String(level.getBlock(x, y, z).id) != 'cobblemon_battle_tower:holo_battle_tower') return
    buildStadiumPillars(server, corner)
  })
})
