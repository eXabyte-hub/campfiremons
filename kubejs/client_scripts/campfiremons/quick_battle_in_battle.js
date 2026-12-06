// Hides Cobblemon Quick Battle's target panel while a Cobblemon battle is open [asked for on 2026-12-06: the panel sat
// on top of the battle's own HUD in the top left].
//
// The mod draws the panel from RenderGuiEvent.Post whenever a wild Pokémon is targeted, in a battle or not, and the
// only thing it checks first is its own Show Overlay setting (QuickBattleConfig.isShowOverlay). So while
// CobblemonClient has a battle, this turns that setting off in memory, and when the battle ends it puts back whatever
// it was. Nothing is written to the mod's config file (QuickBattleConfig.save() is never called here). Players who
// turned the panel off themselves keep it off.

const $QuickBattleConfig = Java.loadClass('quick.battle.config.QuickBattleConfig')
const $QuickBattleCobblemonClient = Java.loadClass('com.cobblemon.mod.common.client.CobblemonClient')
const $QuickBattleClientTick = Java.loadClass('net.neoforged.neoforge.client.event.ClientTickEvent$Post')

let quickBattlePanelHidden = false
let quickBattlePanelWasShown = true
let quickBattlePanelFailed = false

NativeEvents.onEvent($QuickBattleClientTick, event => {
  try {
    let config = $QuickBattleConfig.get()
    let inBattle = $QuickBattleCobblemonClient.INSTANCE.getBattle() != null
    if (inBattle && !quickBattlePanelHidden) {
      quickBattlePanelWasShown = config.isShowOverlay()
      config.setShowOverlay(false)
      quickBattlePanelHidden = true
    } else if (!inBattle && quickBattlePanelHidden) {
      config.setShowOverlay(quickBattlePanelWasShown)
      quickBattlePanelHidden = false
    }
  } catch (e) {
    // Never let this break the client's tick: the panel just stays as the mod draws it. Logged once, not every tick.
    if (!quickBattlePanelFailed) console.error('[campfiremons] Quick Battle panel in battles: ' + e)
    quickBattlePanelFailed = true
  }
})
