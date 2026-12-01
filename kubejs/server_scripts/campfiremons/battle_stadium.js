// The Battle Stadium, server side (startup_scripts/campfiremons/battle_stadium.js holds where the stadiums are and stops
// Cobblemon's wild spawns in them):
//  - no vanilla mobs spawn naturally inside one;
//  - no wandering RCT trainers either: RCT adds its trainers straight to the world, so they're cancelled as they join,
//    and any that walk in are sent off (every 30 s) unless they're in a battle. Trainers placed for good (gyms) are
//    left alone, and the Battle Tower's own trainers are a different entity.
//  - once a stadium has been placed out in the sea, its island is filled in below the water down to the sea bed, and a
//    slope runs out from its shore under the water, shallow at first, then down until it meets the real sea bed, its
//    top a patchy mix of gravel, sand, stone and clay (asked for in that order: about 4:3:2:1), with seagrass and now
//    and then kelp, so the island rises out of the sea floor and doesn't
//    stand on it like a brick (the pier's posts go down to the bottom too). The template only holds what's above the
//    water, since the depth varies; each stadium gets this once (server persistentData), a few columns a tick.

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
  let box = new $StadiumAABB(cx + s.midX - s.semiX, cy, cz + s.midZ - s.semiZ,
    cx + s.midX + s.semiX, cy + s.height, cz + s.midZ + s.semiZ)
  level.getEntitiesOfClass($StadiumTrainerMob, box).forEach(t => {
    if (stadiumUnwantedTrainer(t) && global.inBattleStadium(level.dimension, t.x, t.y, t.z)) t.discard()
  })
}

const $StadiumBlocks = Java.loadClass('net.minecraft.world.level.block.Blocks')
const $StadiumMutablePos = Java.loadClass('net.minecraft.core.BlockPos$MutableBlockPos')
const $StadiumRegistries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')

// A block state's block id, as a string (KubeJS's wrapped blocks have no equals() to compare them with)
function stadiumBlockId(state) {
  return String($StadiumRegistries.BLOCK.getKey(state.getBlock()))
}

const STADIUM_SLOPE_MAX = 64       // the furthest out from the shore the underwater slope can run
const STADIUM_MAX_DEPTH = 96       // the deepest any column is filled
const STADIUM_COLUMNS_PER_TICK = 60  // the sea round here is often 30-50 deep: a few thousand blocks a tick
const STADIUM_SET_FLAGS = 2        // tell clients; no neighbour updates (the water round it is still)

const stadiumIslandJobs = {}       // corner key -> {corner, columns, next, blocks}

function stadiumIslandKey(corner) {
  return 'campfiremonsStadiumIsland_' + corner.join('_')
}

// How deep the water is over the slope, d blocks out from the shore: a shallow shelf first, then a steadier fall, about
// 48 deep by the slope's end (oceans here are often that deep)
function stadiumSlopeDepth(d) {
  return d <= 7 ? 1 + Math.floor((d - 1) / 2.5) : 3 + Math.floor((d - 7) / 1.25)
}

// Gentle bumps in the slope, -1 to 1, so it isn't a perfect cone
function stadiumSlopeBump(x, z) {
  return Math.round(0.6 * (Math.sin(x * 0.21 + z * 0.13) + Math.sin(x * 0.07 - z * 0.17)))
}

// A steady 0-1 for each column, for the odd patch and plant
function stadiumColumnRoll(x, z, salt) {
  let h = Math.sin(x * 12.9898 + z * 78.233 + salt * 37.719) * 43758.5453
  return h - Math.floor(h)
}

// What a column is filled with going down: the top three of its kind, then stone; the pier's posts carry on as posts
const STADIUM_FILL = { sand: 0, dirt: 1, post: 2, gravel: 3, clay: 4, stone: 5 }

// The slope's top: patches about 3 blocks across, and one block in four picked on its own, in these shares
const STADIUM_SLOPE_MIX = [[STADIUM_FILL.gravel, 0.4], [STADIUM_FILL.sand, 0.3], [STADIUM_FILL.stone, 0.2],
  [STADIUM_FILL.clay, 0.1]]
const STADIUM_PATCH = 3

function stadiumFillState(kind, k) {
  if (kind == STADIUM_FILL.post) return $StadiumBlocks.STRIPPED_SPRUCE_LOG.defaultBlockState()
  if (k >= 3) return $StadiumBlocks.STONE.defaultBlockState()
  let block = kind == STADIUM_FILL.dirt ? $StadiumBlocks.DIRT : kind == STADIUM_FILL.gravel ? $StadiumBlocks.GRAVEL :
    kind == STADIUM_FILL.clay ? $StadiumBlocks.CLAY : kind == STADIUM_FILL.stone ? $StadiumBlocks.STONE : $StadiumBlocks.SAND
  return block.defaultBlockState()
}

function stadiumSlopeKind(x, z) {
  let roll = stadiumColumnRoll(x, z, 4) < 0.25 ? stadiumColumnRoll(x, z, 5) :
    stadiumColumnRoll(Math.floor(x / STADIUM_PATCH), Math.floor(z / STADIUM_PATCH), 6)
  for (let i = 0; i < STADIUM_SLOPE_MIX.length; i++) {
    if (roll < STADIUM_SLOPE_MIX[i][1]) return STADIUM_SLOPE_MIX[i][0]
    roll -= STADIUM_SLOPE_MIX[i][1]
  }
  return STADIUM_SLOPE_MIX[0][0]
}

// Water (and what grows in it, which is waterlogged), air, lava: filled in
function stadiumFillsThrough(state) {
  return state.isAir() || !state.getFluidState().isEmpty()
}

// Plans the filling from what was placed. The template's bottom layer (the corner's y) is a footing one below the
// water's top layer (tools/gen_battle_stadium.py FOOTING): the island's columns are the ones with land in it, filled
// in from under it. Round them, the slope: each column out to STADIUM_SLOPE_MAX takes its distance
// from the nearest shore column and gets its top that far under the water, unless the sea bed is already that high,
// which is where the slope stops. Columns are [x, z, top y, fill kind, plant].
function planStadiumIsland(level, corner) {
  let [cx, base, cz] = corner
  let water = base + 1                  // the water's top layer
  let s = global.battleStadiums
  let pad = STADIUM_SLOPE_MAX, gw = s.w + 2 * pad, gl = s.l + 2 * pad
  let near = []                     // per cell: the index of its nearest land cell, -1 unseen
  for (let n = 0; n < gw * gl; n++) near.push(-1)
  let columns = [], queue = []
  let pos = new $StadiumMutablePos()
  for (let i = pad; i < gw - pad; i++) {
    for (let j = pad; j < gl - pad; j++) {
      let x = cx + i - pad, z = cz + j - pad
      let state = level.getBlockState(pos.set(x, base, z))
      if (stadiumFillsThrough(state)) continue
      let id = stadiumBlockId(state)
      if (id == 'minecraft:stripped_spruce_log') {
        columns.push([x, z, base - 1, STADIUM_FILL.post, false])
        continue                        // the pier isn't land: no slope round it
      }
      if (id == 'minecraft:spruce_planks' || id == 'minecraft:spruce_fence') continue
      columns.push([x, z, base - 1, id == 'minecraft:sandstone' ? STADIUM_FILL.sand : STADIUM_FILL.dirt, false])
      near[i * gl + j] = i * gl + j
      queue.push(i * gl + j)
    }
  }
  for (let q = 0; q < queue.length; q++) {
    let c = queue[q], src = near[c]
    let i = Math.floor(c / gl), j = c % gl, si = Math.floor(src / gl), sj = src % gl
    for (let di = -1; di <= 1; di++) {
      for (let dj = -1; dj <= 1; dj++) {
        let ni = i + di, nj = j + dj
        if ((!di && !dj) || ni < 0 || nj < 0 || ni >= gw || nj >= gl) continue
        let n = ni * gl + nj
        if (near[n] >= 0) continue
        near[n] = src
        let d = Math.sqrt((ni - si) * (ni - si) + (nj - sj) * (nj - sj))
        if (d > STADIUM_SLOPE_MAX) continue
        let x = cx + ni - pad, z = cz + nj - pad
        let top = Math.min(water - 1, water - stadiumSlopeDepth(d) + stadiumSlopeBump(x, z))
        if (!stadiumFillsThrough(level.getBlockState(pos.set(x, top, z)))) continue   // the sea bed: the slope ends
        columns.push([x, z, top, stadiumSlopeKind(x, z), true])
        queue.push(n)
      }
    }
  }
  return columns
}

// Seagrass on some of the slope, and now and then kelp where it's deep enough
function plantStadiumSlope(level, pos, x, z, top, surface) {
  let water = surface - top            // blocks of water over the top
  let roll = stadiumColumnRoll(x, z, 2)
  if (water >= 6 && roll < 0.04) {
    let height = Math.min(water - 2, 2 + Math.floor(stadiumColumnRoll(x, z, 3) * 5))
    for (let k = 1; k <= height; k++) {
      if (stadiumBlockId(level.getBlockState(pos.set(x, top + k, z))) != 'minecraft:water') return
      level.setBlock(pos, (k == height ? $StadiumBlocks.KELP : $StadiumBlocks.KELP_PLANT).defaultBlockState(), STADIUM_SET_FLAGS)
    }
  } else if (water >= 2 && roll < 0.2) {
    if (stadiumBlockId(level.getBlockState(pos.set(x, top + 1, z))) == 'minecraft:water')
      level.setBlock(pos, $StadiumBlocks.SEAGRASS.defaultBlockState(), STADIUM_SET_FLAGS)
  }
}

function stadiumIslandStep(level, job) {
  let pos = new $StadiumMutablePos()
  let surface = job.corner[1] + 1     // the water's top layer, one above the template's footing
  let end = Math.min(job.next + STADIUM_COLUMNS_PER_TICK, job.columns.length)
  for (; job.next < end; job.next++) {
    let [x, z, top, kind, slope] = job.columns[job.next]
    let filled = 0
    for (let y = top, k = 0; y > top - STADIUM_MAX_DEPTH; y--, k++) {
      if (!stadiumFillsThrough(level.getBlockState(pos.set(x, y, z)))) break
      level.setBlock(pos, stadiumFillState(kind, k), STADIUM_SET_FLAGS)
      filled++
    }
    job.blocks += filled
    if (slope && filled) plantStadiumSlope(level, pos, x, z, top, surface)
  }
  return job.next >= job.columns.length
}

// Every tick while an island is being filled in; every 30 s, for each stadium whose terminal is loaded: trainers sent
// off, and the island's filling started if it hasn't been done (a stadium is there once its terminal is, so that starts
// soon after the /place template, and never before).
ServerEvents.tick(event => {
  let server = event.server
  let level = server.overworld()
  Object.keys(stadiumIslandJobs).forEach(key => {
    let job = stadiumIslandJobs[key]
    if (!stadiumIslandStep(level, job)) return
    server.persistentData.putBoolean(key, true)
    delete stadiumIslandJobs[key]
    console.info(`[campfiremons] battle stadium at ${job.corner.join(' ')}: island filled in under the water, ` +
      `${job.columns.length} columns, ${job.blocks} blocks`)
  })
  if (server.tickCount % 600 != 0) return
  let s = global.battleStadiums
  s.corners.forEach(corner => {
    let [x, y, z] = s.terminal.map((d, i) => d + corner[i])
    if (!level.isLoaded(new BlockPos(x, y, z))) return
    sendOffStadiumTrainers(level, corner)
    let key = stadiumIslandKey(corner)
    if (server.persistentData.getBoolean(key) || stadiumIslandJobs[key]) return
    if (String(level.getBlock(x, y, z).id) != 'cobblemon_battle_tower:holo_battle_tower') return
    let columns = planStadiumIsland(level, corner)
    stadiumIslandJobs[key] = { corner: corner, columns: columns, next: 0, blocks: 0 }
    console.info(`[campfiremons] battle stadium at ${corner.join(' ')}: filling in the island under the water, ` +
      `${columns.length} columns`)
  })
})
