// Calling a thunderstorm (asked for on 2026-12-03): while it's raining, a trident with Channeling that hits a lightning
// rod out in the rain turns the rain into a thunderstorm. Kyogre, Thundurus, Tapu Koko and Zeraora only come out in
// thunderstorms (tools/gen_legend_spawns.py), which otherwise turn up when they like. Only from rain, so it can't make
// weather out of a clear sky, and once per rain: once it's thundering, vanilla Channeling takes over (a strike on the rod).
//
// The storm lasts as long as the rain had left, and at least STORM_MIN_TICKS. The strike that marks it is visual only,
// so it doesn't burn the roof the rod is on or hurt whoever's standing by. Everyone is told who called it, since the
// weather is the whole overworld's.
//
// A startup script so the NeoForge hook is made once per game, not again on every /reload. ProjectileImpactEvent fires
// in the projectile's tick, on both sides: so it checks for the server, and it never lets anything out (anything thrown
// here lands in that tick, see battle_stadium.js). KubeJS shadows Entity.level() with a `level` property, so it reads that.

const $StormImpactEvent = Java.loadClass('net.neoforged.neoforge.event.entity.ProjectileImpactEvent')
const $StormRegistries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
const $StormEntityType = Java.loadClass('net.minecraft.world.entity.EntityType')
const $StormComponent = Java.loadClass('net.minecraft.network.chat.Component')
const $StormFormatting = Java.loadClass('net.minecraft.ChatFormatting')

const STORM_MIN_TICKS = 6000   // 5 minutes

function stormId(registry, value) {
  return String(registry.getKey(value))
}

function stormHasChanneling(stack) {
  if (!stack || stack.isEmpty()) return false
  return stack.getEnchantments().keySet().stream().anyMatch(holder => String(holder.getRegisteredName()) == 'minecraft:channeling')
}

// The player who threw it, or null.
function stormThrower(trident) {
  let owner = trident.getOwner()
  return owner && stormId($StormRegistries.ENTITY_TYPE, owner.getType()) == 'minecraft:player' ? owner : null
}

function stormHint(player, message) {
  if (player) player.displayClientMessage($StormComponent.literal(message).withStyle($StormFormatting.GRAY), true)
}

NativeEvents.onEvent($StormImpactEvent, event => {
  try {
    let trident = event.getProjectile()
    if (stormId($StormRegistries.ENTITY_TYPE, trident.getType()) != 'minecraft:trident') return
    let level = trident.level
    if (level.isClientSide() || String(level.dimension) != 'minecraft:overworld') return
    let hit = event.getRayTraceResult()
    if (String(hit.getType()) != 'BLOCK') return
    let pos = hit.getBlockPos()
    if (stormId($StormRegistries.BLOCK, level.getBlockState(pos).getBlock()) != 'minecraft:lightning_rod') return
    if (!stormHasChanneling(trident.getWeaponItem())) return

    let data = level.getLevelData()
    if (data.isThundering()) return
    let player = stormThrower(trident)
    if (!data.isRaining()) return stormHint(player, 'The sky is clear: a storm can only be called while it rains.')
    if (!level.isRainingAt(pos.above())) return stormHint(player, 'The lightning rod has to be out in the rain.')

    level.setWeatherParameters(0, Math.max(data.getRainTime(), STORM_MIN_TICKS), true, true)
    let bolt = $StormEntityType.LIGHTNING_BOLT.create(level)
    bolt.setPos(pos.getX() + 0.5, pos.getY() + 1, pos.getZ() + 0.5)
    bolt.setVisualOnly(true)
    level.addFreshEntity(bolt)

    let who = player ? player.getGameProfile().getName() : 'Someone'
    level.getServer().getPlayerList().broadcastSystemMessage(
      $StormComponent.literal(`⚡ ${who} called down a thunderstorm.`).withStyle($StormFormatting.YELLOW), false)
  } catch (e) {
    console.error('[campfiremons] storm calling failed: ' + e)
  }
})
