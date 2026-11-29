// Ultra Space wormholes open for Stage 6+ players only, at random times (asked for on 2026-11-26 and 2026-11-27).
// Cobblemon Ultra-Beasts' own spawner rolls 1 in WORMHOLE_SPAWN_CHANCE every TRY_SPAWN_INTERVAL ticks and opens the one
// wormhole next to a random overworld player of any stage: at its default 1 in 2000 per 20 s, about one every 11 hours,
// and often next to someone ultra_space.js turns away. config/cobblemon_ultrabeast/main.json sets its chance to 1 in a
// billion, and this opens them instead, through the mod's own forceSpawnToPlayer (its /ultrabeasts wormhole spawn),
// next to a Stage 6+ player in the overworld. Entering still takes a right-click.
//
// v0.1.50 rolled 1 in 90 every 20 s (about 30 minutes on average), which can open three in half an hour (it did, on
// 2026-11-26). Now each wormhole is followed by a random wait of WORMHOLE_GAP_MIN to WORMHOLE_GAP_MAX minutes, an hour on
// average. The wait only counts down while a Stage 6+ player is in the overworld, no wormhole is open and nobody is in
// Ultra Space, and it's kept in the server's persistent data, so restarts don't reset it.
//
// The mod's forceSpawnToPlayer opens the wormhole right where the player stands (only its own random spawner looks for
// a spot 6-20 blocks away), so since 2026-11-29 [asked for: near the player, not at their feet] the new wormhole is
// moved to a clear spot WORMHOLE_NEAR_MIN to WORMHOLE_NEAR_MAX blocks away, floating WORMHOLE_FLOAT above the ground
// (or at head height when the player is underground). forceSpawnToPlayer starts with an opening animation entity that
// keeps the wormhole's position as TargetX/Y/Z in its saved data, moves to it on its first tick and opens the wormhole
// there; this rewrites that target before the first tick. With no clear spot in 40 tries it stays where it opened.

const $UbWormhole = Java.loadClass('dev.darcosse.ultrabeasts.entity.WormholeEntity')
const $UbSession = Java.loadClass('dev.darcosse.ultrabeasts.handler.UltraSpaceSession')

const $UbEntities = Java.loadClass('dev.darcosse.ultrabeasts.registry.ModEntities')
const $UbCompound = Java.loadClass('net.minecraft.nbt.CompoundTag')
const $UbBlockPos = Java.loadClass('net.minecraft.core.BlockPos')
const $UbHeightmap = Java.loadClass('net.minecraft.world.level.levelgen.Heightmap$Types')

const WORMHOLE_CHECK_TICKS = 400 // 20 s
const WORMHOLE_NEAR_MIN = 8 // blocks from the player
const WORMHOLE_NEAR_MAX = 14
const WORMHOLE_FLOAT = 3 // blocks above the ground, like the mod's own spawner
const WORMHOLE_MAX_DROP = 10 // ground further than this above or below the player counts as underground
const WORMHOLE_GAP_MIN = 30 // minutes
const WORMHOLE_GAP_MAX = 90
const WORMHOLE_WAIT_KEY = 'campfiremonsWormholeWait' // ticks left

function wormholeEligible(player) {
  if (player.isSpectator() || player.isCreative()) return false
  return global.campfiremons.playerStage(player) >= global.campfiremonsConfig.tiers.beast_paradox.stage
}

// Open air around and above a spot: three blocks wide, from one below to three above.
function wormholeClear(level, x, y, z) {
  for (let dy = -1; dy <= 3; dy++) {
    for (let dx = -1; dx <= 1; dx++) {
      for (let dz = -1; dz <= 1; dz++) {
        if (!level.getBlockState(new $UbBlockPos(x + dx, y + dy, z + dz)).isAir()) return false
      }
    }
  }
  return true
}

// [x, y, z] of a clear spot near the player, or null.
function wormholeSpotNear(level, player) {
  let px = Math.floor(player.x), py = Math.floor(player.y), pz = Math.floor(player.z)
  for (let i = 0; i < 40; i++) {
    let r = WORMHOLE_NEAR_MIN + Math.random() * (WORMHOLE_NEAR_MAX - WORMHOLE_NEAR_MIN)
    let a = Math.random() * 2 * Math.PI
    let x = px + Math.round(r * Math.cos(a)), z = pz + Math.round(r * Math.sin(a))
    if (!level.hasChunkAt(new $UbBlockPos(x, py, z))) continue
    let ground = level.getHeight($UbHeightmap.MOTION_BLOCKING_NO_LEAVES, x, z)
    let y = Math.abs(ground - py) <= WORMHOLE_MAX_DROP ? ground + WORMHOLE_FLOAT : py + 1
    if (wormholeClear(level, x, y, z)) return [x, y, z]
  }
  return null
}

// Moves the wormhole that just started opening at the player's feet; returns where to, or null if it stayed.
function moveNewWormhole(level, player) {
  let spot = wormholeSpotNear(level, player)
  if (!spot) return null
  let moved = null
  level.getEntities($UbEntities.WORMHOLE_ANIMATION, e => true).forEach(anim => {
    if (moved || anim.distanceToSqr(player) > 25) return
    let tag = anim.saveWithoutId(new $UbCompound())
    tag.putInt('TargetX', spot[0])
    tag.putInt('TargetY', spot[1])
    tag.putInt('TargetZ', spot[2])
    anim.load(tag)
    moved = spot
  })
  return moved
}

function nextWormholeWait() {
  return Math.round((WORMHOLE_GAP_MIN + Math.random() * (WORMHOLE_GAP_MAX - WORMHOLE_GAP_MIN)) * 60 * 20)
}

// One check with these eligible players; returns what happened, for the log and for tests.
function ultraWormholeStep(server, eligible) {
  let overworld = server.overworld()
  if ($UbWormhole.hasActiveWormhole(overworld) || $UbSession.isOccupied(server)) return 'busy'
  let data = server.persistentData
  if (!data.contains(WORMHOLE_WAIT_KEY)) {
    data.putInt(WORMHOLE_WAIT_KEY, nextWormholeWait())
    console.info(`[campfiremons] first Ultra Space wormhole in ${Math.round(data.getInt(WORMHOLE_WAIT_KEY) / 1200)} min of Stage 6+ play`)
  }
  let left = data.getInt(WORMHOLE_WAIT_KEY) - WORMHOLE_CHECK_TICKS
  if (left > 0) {
    data.putInt(WORMHOLE_WAIT_KEY, left)
    return 'waiting'
  }
  let player = eligible[Math.floor(Math.random() * eligible.length)]
  if (!$UbWormhole.forceSpawnToPlayer(overworld, player, null)) {
    data.putInt(WORMHOLE_WAIT_KEY, 0) // try again next check
    return 'failed'
  }
  let spot = moveNewWormhole(overworld, player)
  let where = spot ? `${Math.round(Math.hypot(spot[0] - player.x, spot[2] - player.z))} blocks from` : 'at the feet of'
  data.putInt(WORMHOLE_WAIT_KEY, nextWormholeWait())
  console.info(`[campfiremons] Ultra Space wormhole opened ${where} ${player.username}; the next in ${Math.round(data.getInt(WORMHOLE_WAIT_KEY) / 1200)} min of Stage 6+ play`)
  return 'opened'
}

ServerEvents.tick(event => {
  let server = event.server
  if (server.tickCount % WORMHOLE_CHECK_TICKS != 0) return
  let eligible = []
  server.getPlayerList().getPlayers().forEach(p => {
    if (String(p.level.dimension) == 'minecraft:overworld' && wormholeEligible(p)) eligible.push(p)
  })
  if (eligible.length > 0) ultraWormholeStep(server, eligible)
})
