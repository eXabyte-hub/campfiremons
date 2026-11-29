// Right-click the Weather Report (startup_scripts/campfiremons/weather_report.js) for the overworld's weather, its next
// change, the time of day and the moon (asked for on 2026-11-29). It isn't used up.
//
// The forecast is exact as far as it goes: Minecraft counts down to each weather change in advance. The overworld keeps
// two timers, one for rain and one for thunder, and a thunderstorm is the two at once (ServerLevel.advanceWeatherCycle).
// When a timer runs out its weather flips and a new random length is drawn, so only the next change of each is known:
// rain lasts 10-20 min and dry spells 10-150 min; thunder lasts 3-13 min and gaps between it 10-150 min. Sleeping
// through rain, and /weather, reset the timers. Times of day follow Cobblemon's spawn time ranges (TimeRange): day
// 23460-12541, night 12542-23459, dawn 22300-166, dusk 11834-13701 (ticks of the 24000-tick day).

const $WeatherGameRules = Java.loadClass('net.minecraft.world.level.GameRules')

const TICKS_PER_MIN = 1200
const RAIN_MIN_TICKS = 12000, RAIN_MAX_TICKS = 24000          // how long rain lasts once it starts
const THUNDER_MIN_TICKS = 3600, THUNDER_MAX_TICKS = 15600     // how long thunder lasts once it starts
const MOON_PHASES = ['Full moon', 'Waning gibbous', 'Last quarter', 'Waning crescent', 'New moon', 'Waxing crescent',
  'First quarter', 'Waxing gibbous']
// Where each of Cobblemon's spawn time ranges starts, in ticks of the day
const DAY_STARTS = [[11834, 'dusk'], [12542, 'night'], [22300, 'dawn'], [23460, 'day']]

function aboutMinutes(ticks) {
  let min = Math.round(ticks / TICKS_PER_MIN)
  if (min < 1) return 'under a minute'
  if (min < 60) return `about ${min} min`
  let h = Math.floor(min / 60), m = min % 60
  return m ? `about ${h} h ${m} min` : `about ${h} h`
}

// Whether a thunderstorm comes with the next rain, when it's dry now: 'yes', 'maybe' or 'no'.
function stormWithNextRain(rainIn, thunderOn, thunderIn) {
  if (thunderOn) return rainIn < thunderIn ? 'yes' : 'no'   // thunder is already counting, so it stays on until thunderIn
  if (thunderIn <= rainIn) {                                 // thunder turns on first and lasts 3-13 min
    let gap = rainIn - thunderIn
    return gap < THUNDER_MIN_TICKS ? 'yes' : gap < THUNDER_MAX_TICKS ? 'maybe' : 'no'
  }
  let gap = thunderIn - rainIn                               // rain starts first and lasts 10-20 min
  return gap < RAIN_MIN_TICKS ? 'yes' : gap < RAIN_MAX_TICKS ? 'maybe' : 'no'
}

// [now, next] for the overworld's weather.
function weatherLines(overworld) {
  let data = overworld.getLevelData()
  let raining = data.isRaining(), thundering = data.isThundering()
  let now = raining && thundering ? 'Thunderstorm' : raining ? 'Rain' : 'Clear'
  if (!overworld.getGameRules().getBoolean($WeatherGameRules.RULE_WEATHER_CYCLE)) return [now, 'The weather is fixed: the weather cycle is off.']
  let clearFor = data.getClearWeatherTime()
  if (clearFor > 0) return [now, `Held clear by a command for ${aboutMinutes(clearFor)}.`]
  let rainIn = data.getRainTime(), thunderIn = data.getThunderTime()
  if (rainIn <= 0 || thunderIn <= 0) return [now, 'About to change: check again in a moment.']
  if (raining && thundering) {
    return [now, thunderIn < rainIn
      ? `The thunder stops in ${aboutMinutes(thunderIn)}, the rain in ${aboutMinutes(rainIn)}.`
      : `The storm ends in ${aboutMinutes(rainIn)}.`]
  }
  if (raining) {
    return [now, thunderIn < rainIn
      ? `Thunder rolls in ${aboutMinutes(thunderIn)}, so a thunderstorm. The rain stops in ${aboutMinutes(rainIn)}.`
      : `The rain stops in ${aboutMinutes(rainIn)}.`]
  }
  let storm = stormWithNextRain(rainIn, thundering, thunderIn)
  let tail = storm == 'yes' ? ', and it turns into a thunderstorm.' : storm == 'maybe' ? ', and it may turn into a thunderstorm.' : '.'
  return [now, `Rain starts in ${aboutMinutes(rainIn)}${tail}`]
}

// What falls where the player stands, when it rains: '' (rain), ' (snow here)' or ' (none falls here)'.
function localNote(player) {
  try {
    let pos = player.blockPosition()
    let precipitation = String(player.level.getBiome(pos).value().getPrecipitationAt(pos))
    return precipitation == 'NONE' ? ' (none falls here)' : precipitation == 'SNOW' ? ' (snow here)' : ''
  } catch (e) {
    return ''
  }
}

function clockTime(tick) {
  let hour = (Math.floor(tick / 1000) + 6) % 24
  let minute = Math.floor((tick % 1000) * 60 / 1000)
  return `${hour % 12 || 12}:${minute < 10 ? '0' : ''}${minute} ${hour < 12 ? 'am' : 'pm'}`
}

// The time line: the clock, which of Cobblemon's time ranges it is (they overlap: dawn is the end of the night and the
// start of the day, dusk the reverse), and the next two to begin.
function timeLine(tick) {
  let now = []
  if (tick >= 22300 || tick <= 166) now.push('dawn')
  if (tick >= 11834 && tick <= 13701) now.push('dusk')
  now.push(tick >= 12542 && tick <= 23459 ? 'night' : 'day')
  let next = DAY_STARTS.map(([start, name]) => [(start - tick + 24000) % 24000 || 24000, name])
    .filter(([wait, name]) => now.indexOf(name) < 0)
    .sort((a, b) => a[0] - b[0]).slice(0, 2)
    .map(([wait, name], i) => `${i ? name : name.charAt(0).toUpperCase() + name.slice(1)} in ${aboutMinutes(wait)}`)
  let label = now.join(', ')
  return `${clockTime(tick)}, ${label}. ${next.join(', ')}.`
}

// The moon tonight (or now, at night) and how many nights to the next full moon. The phase counts up at 6 am.
function moonLine(total) {
  let tick = total % 24000
  let atNight = tick >= 12542 && tick <= 23459
  let phase = (Math.floor(total / 24000) + (tick > 23459 ? 1 : 0)) % 8
  let fullIn = (8 - phase) % 8
  return `${MOON_PHASES[phase]}${atNight ? '' : ' tonight'}` +
    (fullIn == 0 ? '.' : `. Full moon in ${fullIn} night${fullIn == 1 ? '' : 's'}.`)
}

ItemEvents.rightClicked('campfiremons:weather_report', event => {
  let player = event.player
  let overworld = event.server.overworld()
  let [now, next] = weatherLines(overworld)
  let inOverworld = String(player.level.dimension) == 'minecraft:overworld'
  let total = overworld.getLevelData().getDayTime()

  player.tell(Text.gold('Weather Report').append(Text.gray(inOverworld ? '' : ' (overworld: no weather here)')))
  player.tell(Text.gray('Now: ').append(Text.white(now + (inOverworld && now != 'Clear' ? localNote(player) : ''))))
  player.tell(Text.gray('Next: ').append(Text.white(next)))
  player.tell(Text.gray('Time: ').append(Text.white(timeLine(total % 24000))))
  player.tell(Text.gray('Moon: ').append(Text.white(moonLine(total))))
  event.cancel()
})

ServerEvents.recipes(event => {
  event.shapeless('campfiremons:weather_report', ['minecraft:paper', 'minecraft:clock', 'minecraft:lightning_rod'])
    .id('campfiremons:crafting/weather_report')
})
