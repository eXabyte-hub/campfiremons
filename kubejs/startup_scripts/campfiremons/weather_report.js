// The Weather Report (asked for on 2026-11-29): right-click it for the overworld's weather, what it does next and when,
// the time of day and the moon (server_scripts/campfiremons/weather_report.js, which also holds the recipe). Several
// wild legendaries only come out in rain, thunderstorms, at dawn or dusk, or on a full moon (tools/gen_legend_spawns.py).
// Registered here because items have to exist on both client and server. Texture: tools/art/gen_weather_report.py.

StartupEvents.registry('item', event => {
  event.create('campfiremons:weather_report').displayName('Weather Report').maxStackSize(1).rarity('uncommon')
    .texture('campfiremons:item/weather_report')
})
