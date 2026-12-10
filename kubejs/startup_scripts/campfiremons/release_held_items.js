// Released Pokémon give back their held item [asked for on 2026-12-10]. Cobblemon's release (PC or party) removes the
// Pokémon and its held item goes with it, so a Leftovers or Choice Band left on a Pokémon was lost for good; so was a
// cosmetic item (Cobblemon 1.7+'s second slot), which is given back the same way. Every release, including PC Plus's
// and More Cobblemon Tweaks' buttons, goes through Cobblemon's two release handlers, which fire
// POKEMON_RELEASED_EVENT_POST (forwarded by cobblemon_hooks.js) after the Pokémon is gone from storage.
// Each item goes into the player's inventory, or drops at their feet if it's full, with one line in chat.

global.campfiremons = global.campfiremons || {}
global.campfiremons.onPokemonReleased = event => {
  let player = event.player
  let pokemon = event.pokemon
  if (!player || !pokemon) return
  // remove*Item() returns the item and clears the slot, so it can't come back twice (an empty stack if another
  // mod cancels the change, which leaves things as they were: the item is lost with the Pokémon)
  let slots = [
    { name: 'held', peek: () => pokemon.heldItem(), remove: () => pokemon.removeHeldItem() },
    { name: 'cosmetic', peek: () => pokemon.cosmeticItem(), remove: () => pokemon.removeCosmeticItem() }
  ]
  slots.forEach(slot => {
    if (slot.peek().isEmpty()) return
    let stack = slot.remove()
    if (stack.isEmpty()) return
    let itemName = stack.getHoverName().copy()
    let itemId = String(stack.id)
    let count = stack.getCount()
    player.getInventory().add(stack) // takes what fits; whatever is left stays in stack
    let dropped = !stack.isEmpty()
    if (dropped) player.drop(stack, false)
    player.tell(Text.gray('').append(pokemon.getDisplayName(false)).append("'s ")
      .append(count > 1 ? Text.of(count + ' ').append(itemName) : itemName)
      .append(dropped ? ' dropped at your feet (your inventory is full).' : ' went back to your inventory.'))
    console.info(`[campfiremons] ${player.gameProfile.name} released ${pokemon.species.name} with ${slot.name} item ` +
      `${count} ${itemId}${dropped ? ' (dropped)' : ''}`)
  })
}
