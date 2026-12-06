// /sins: take Relics' Ring of the Seven Deadly Sins off and put it back on [asked for on 2026-12-06: "sometimes the buffs
// just make you too quick and stuff which makes it hard to build"].
//
// The ring is cursed on purpose: Relics cancels any click on its Curios slot outside Creative and hurts the player for
// trying (RingOfTheSevenDeadlySinsItem$CommonEvents.onSlotClick), and its seven sins are always on. This moves it
// through the Curios API instead: off takes it out of its slot into the inventory, on puts one from the inventory into
// an empty ring slot. Curios notices the change on its next tick and runs the ring's own onUnequip/onEquip (which add
// and remove Gluttony's stat changes), and the stack moves whole, so the relic's level and experience go with it.
//
//   /sins        whether you're wearing it, and how to switch
//   /sins off    take it off into your inventory
//   /sins on     put it back on

const $SinsCuriosApi = Java.loadClass('top.theillusivec4.curios.api.CuriosApi')
const $SinsCurioChange = Java.loadClass('top.theillusivec4.curios.api.event.CurioChangeEvent')
const $SinsRegistries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
const $SinsItemStack = Java.loadClass('net.minecraft.world.item.ItemStack')

const SINS_RING = 'relics:ring_of_the_seven_deadly_sins'
const SINS_HINT_KEY = 'campfiremonsSinsHint'

function isSinsRing(stack) {
  return stack && !stack.isEmpty() && String($SinsRegistries.ITEM.getKey(stack.getItem())) == SINS_RING
}

// Every worn copy as { stacks, index }, in any Curios slot type
function wornSinsRings(player) {
  let found = []
  let inventory = $SinsCuriosApi.getCuriosInventory(player)
  if (!inventory.isPresent()) return found
  inventory.get().getCurios().forEach((id, handler) => {
    let stacks = handler.getStacks()
    for (let i = 0; i < stacks.getSlots(); i++) {
      if (isSinsRing(stacks.getStackInSlot(i))) found.push({ stacks: stacks, index: i })
    }
  })
  return found
}

function sinsOff(player) {
  let worn = wornSinsRings(player)
  if (worn.length == 0) {
    player.tell(Text.gray('You\'re not wearing the Ring of the Seven Deadly Sins.'))
    return 0
  }
  worn.forEach(slot => {
    let stack = slot.stacks.getStackInSlot(slot.index).copy()
    slot.stacks.setStackInSlot(slot.index, $SinsItemStack.EMPTY)
    player.give(stack)
  })
  player.tell(Text.gold('You took off the Ring of the Seven Deadly Sins. ').append(Text.gray('/sins on puts it back on.')))
  return 1
}

function sinsOn(player) {
  if (wornSinsRings(player).length > 0) {
    player.tell(Text.gray('You\'re already wearing the Ring of the Seven Deadly Sins.'))
    return 0
  }
  let items = player.inventory.items
  let from = -1
  for (let i = 0; i < items.size() && from < 0; i++) if (isSinsRing(items.get(i))) from = i
  if (from < 0) {
    player.tell(Text.gray('There\'s no Ring of the Seven Deadly Sins in your inventory.'))
    return 0
  }
  let inventory = $SinsCuriosApi.getCuriosInventory(player)
  let rings = inventory.isPresent() ? inventory.get().getStacksHandler('ring') : null
  if (!rings || !rings.isPresent()) {
    player.tell(Text.red('You have no ring slots to wear it in.'))
    return 0
  }
  let stacks = rings.get().getStacks()
  let free = -1
  for (let i = 0; i < stacks.getSlots() && free < 0; i++) if (stacks.getStackInSlot(i).isEmpty()) free = i
  if (free < 0) {
    player.tell(Text.red('Your ring slots are full: take another ring off first.'))
    return 0
  }
  let source = items.get(from)
  stacks.setStackInSlot(free, source.copyWithCount(1))
  source.shrink(1)
  player.tell(Text.gold('You put on the Ring of the Seven Deadly Sins. ').append(Text.gray('/sins off takes it off again.')))
  return 1
}

ServerEvents.commandRegistry(event => {
  let Commands = event.commands
  let run = (ctx, action) => {
    try {
      return action(ctx.source.playerOrException)
    } catch (e) {
      console.error('[campfiremons] /sins: ' + e)
      ctx.source.playerOrException.tell(Text.red('That didn\'t work; tell an admin.'))
      return 0
    }
  }
  event.register(Commands.literal('sins')
    .executes(ctx => run(ctx, player => {
      let wearing = wornSinsRings(player).length > 0
      player.tell(Text.gold('Ring of the Seven Deadly Sins').append(Text.gray(wearing ? ' · you\'re wearing it' : ' · not worn')))
      player.tell(Text.gray('/sins off takes it off into your inventory; /sins on puts it back on.'))
      return 1
    }))
    .then(Commands.literal('off').executes(ctx => run(ctx, sinsOff)))
    .then(Commands.literal('on').executes(ctx => run(ctx, sinsOn))))
})

// The first time a player puts the ring on, tell them about /sins (once per player, kept in their own data)
NativeEvents.onEvent($SinsCurioChange, event => {
  try {
    let player = event.getEntity()
    if (!player || !player.isPlayer() || player.level.isClientSide()) return
    if (!isSinsRing(event.getTo()) || isSinsRing(event.getFrom())) return
    if (player.persistentData.getBoolean(SINS_HINT_KEY)) return
    player.persistentData.putBoolean(SINS_HINT_KEY, true)
    player.tell(Text.gold('The Ring of the Seven Deadly Sins won\'t come off by hand. ')
      .append(Text.gray('Use /sins off to take it off and /sins on to put it back on.')))
  } catch (e) {
    console.error('[campfiremons] sins ring hint: ' + e)
  }
})
