// /series: switch yourself between the post-game series, freeroam and Radical Red [asked for on 2026-12-04].
// Space and Apocalypse (startup data from tools/import_astro_trainers.py) are post-game: only a player whose RCT
// completed-series record has Radical Red can switch (freeroam's cap is 100, so before that it would skip the level
// caps). RCT's own switch (`/rctmod player set series`, ops only) clears the player's beaten-trainer list unless it
// goes into or back out of freeroam; this one calls TrainerPlayerData.setCurrentSeries(series, true), which keeps it.
// Each series' level cap still comes from its own fights (RCT: the next unbeaten key trainer of the current series),
// so Space starts at 15 however far Radical Red got.
//
// Keeping the list isn't enough on its own [fixed 2026-12-06: a player doing Space and Apocalypse side by side lost
// both]: when RCT loads a player's data (login, server start) it re-adds each saved defeat through addProgressDefeat,
// which only takes trainers of the current series (or, in freeroam, the series before it), so every other series'
// progress was dropped at the next login. So each switch also saves the beaten trainers of the series being left in
// the player's own data (CAMPFIREMONS_SERIES_PROGRESS) and puts the saved ones back when the player returns to a
// series, through RCT's addProgressDefeat, which also updates the level cap.
//
//   /series                status and help
//   /series space          start or resume Space          /series apocalypse   start or resume Apocalypse
//   /series unbound        start or resume Unbound         /series open unbound  admins: open Unbound now
//   /series freeroam       no level cap steps (100)        /series radicalred   back to Radical Red
//
// Season 2 [asked for on 2026-12-12]: Unbound is RCT's own third league (tools/gen_unbound.py), post-game like the
// other two and kept the same way. It opens for everyone at one time (UNBOUND_OPENS, or an admin's /series open
// unbound while no date is set), so the players coming back for it start level with each other on fresh teams; until
// then /series unbound says when and how long is left, or that no date is set. With a date, players
// get one line about it when they join, and everyone online gets a title when it opens. The opening, and a reminder
// 24 hours and 1 hour before it, go out with /say, which Simple Discord Link passes on to Discord (its sendSayCommand;
// it doesn't relay tellraw), so the players who aren't online hear it too. An admin can open it early (to test it,
// or if the group agrees): /series open unbound.

const $RunBunRCT = Java.loadClass('com.gitlab.srcmc.rctmod.api.RCTMod')
const $RunBunPlayerState = Java.loadClass('com.gitlab.srcmc.rctmod.api.data.sync.PlayerState')

const RUNBUN_SERIES = {
  space: 'Space', apocalypse: 'Apocalypse', unbound: 'Unbound', freeroam: 'freeroam', radicalred: 'Radical Red'
}

// The series with trainers whose progress /series keeps (freeroam has none of its own)
const RUNBUN_TRAINER_SERIES = ['radicalred', 'space', 'apocalypse', 'unbound']
const CAMPFIREMONS_SERIES_PROGRESS = 'campfiremonsSeriesProgress'

// No date for now [put on hold 2026-12-12; it was Saturday 19 December]: with null, Unbound stays closed until an
// admin runs /series open unbound, nothing counts down, and no reminders go out. To set a date again, fill in both,
// e.g. Date.UTC(2026, 11, 19, 8, 0) (UTC; Brisbane is UTC+10) and 'Saturday 19 December at 6:00 pm Brisbane time'.
const UNBOUND_OPENS = null
const UNBOUND_OPENS_TEXT = ''
const UNBOUND_OPENED_AT = 'campfiremonsUnboundOpenedAt'   // server data: when the opening was announced (ms)
const UNBOUND_REMINDER_DAYS = 14                          // how long after opening the join line carries on
const UNBOUND_OPENED_EARLY = 'campfiremonsUnboundOpen'    // server data: an admin opened it
const UNBOUND_ANNOUNCED = 'campfiremonsUnboundAnnounced'  // server data: the opening has been announced
const UNBOUND_REMINDERS = [[24 * 60, '24 hours'], [60, '1 hour']] // minutes before opening, and how to say it
const UNBOUND_REMINDED = 'campfiremonsUnboundReminded'    // server data: + the minutes, one flag per reminder
const UNBOUND_REMINDER_WINDOW = 10                        // minutes: a reminder missed by more than this is skipped

function unboundIsOpen(server) {
  if (UNBOUND_OPENS != null && Date.now() >= UNBOUND_OPENS) return true
  return server.persistentData.getBoolean(UNBOUND_OPENED_EARLY)
}

// For "Unbound ...": when it opens, or that no date is set yet
function unboundWhen() {
  if (UNBOUND_OPENS == null) return "isn't open yet: the date is still to be announced"
  return `opens ${UNBOUND_OPENS_TEXT} (in ${unboundCountdown()})`
}

// "3 days 4 hours", "5 hours 20 minutes", "12 minutes"
function unboundCountdown() {
  let minutes = Math.max(1, Math.ceil((UNBOUND_OPENS - Date.now()) / 60000))
  let days = Math.floor(minutes / 1440)
  let hours = Math.floor((minutes % 1440) / 60)
  let mins = minutes % 60
  let part = (n, word) => `${n} ${word}${n == 1 ? '' : 's'}`
  if (days > 0) return part(days, 'day') + (hours > 0 ? ' ' + part(hours, 'hour') : '')
  if (hours > 0) return part(hours, 'hour') + (mins > 0 ? ' ' + part(mins, 'minute') : '')
  return part(mins, 'minute')
}

// The level cap Unbound starts at: its first key fight's (unbound_fights.js lists that one first)
function unboundFirstCap() {
  return UNBOUND_FIGHTS[0].level
}

function runBunInSeries(series, ids) {
  let graph = $RunBunRCT.getInstance().getSeriesManager().getGraph(series)
  return ids.filter(id => graph.get(id) != null)
}

function runBunSaved(saved, series) {
  return saved.contains(series) ? String(saved.getString(series)).split(',').filter(id => id) : []
}

// Before leaving a series: save the beaten trainers of the one being left (RCT's list is the truth for it while the
// player is in it; in freeroam, the series before it), and keep any other series' defeats still in RCT's list.
function runBunSaveProgress(player, data) {
  let ids = []
  data.getDefeatedTrainerIds().forEach(id => ids.push(String(id)))
  let current = String(data.getCurrentSeries())
  let leaving = current == 'freeroam' ? String(data.getPreviousSeries()) : current
  let saved = player.persistentData.getCompound(CAMPFIREMONS_SERIES_PROGRESS)
  RUNBUN_TRAINER_SERIES.forEach(series => {
    let inList = runBunInSeries(series, ids)
    let keep = series == leaving ? inList
      : runBunSaved(saved, series).concat(inList.filter(id => runBunSaved(saved, series).indexOf(id) < 0))
    saved.putString(series, keep.join(','))
  })
  player.persistentData.put(CAMPFIREMONS_SERIES_PROGRESS, saved)
}

// After arriving in a series: put its saved beaten trainers back. Back in a series already completed, the last one
// put back makes RCT record the completion again (and show its title), which would add bonus luck on every return, so
// the count is set back.
function runBunRestoreProgress(player, data, series) {
  if (RUNBUN_TRAINER_SERIES.indexOf(series) < 0) return 0
  let saved = player.persistentData.getCompound(CAMPFIREMONS_SERIES_PROGRESS)
  let completions = () => { let n = data.getCompletedSeries().get(series); return n == null ? 0 : Number(n) }
  let before = completions()
  let restored = 0
  runBunSaved(saved, series).forEach(id => { if (data.addProgressDefeat(id)) restored++ })
  if (completions() > before) data.setSeriesCompletion(series, before)
  return restored
}

function runBunState(player) {
  let rct = $RunBunRCT.getInstance()
  let data = rct.getTrainerManager().getData(player)
  return { data: data, state: $RunBunPlayerState.get(player), series: String(data.getCurrentSeries()),
    finishedRadicalRed: data.getCompletedSeries().containsKey('radicalred') }
}

function runBunStatus(player) {
  let s = runBunState(player)
  let name = RUNBUN_SERIES[s.series] || s.series
  player.tell(Text.gold('Trainer series').append(Text.gray(` · you're in ${name}, level cap ${s.state.getLevelCap()}`)))
  if (!s.finishedRadicalRed) {
    player.tell(Text.gray('Space, Apocalypse, Unbound and freeroam open once you\'ve finished Radical Red.'))
    return
  }
  player.tell(Text.gray('/series space, /series apocalypse, /series unbound: start or carry on a series (a fresh ' +
    'team: its level cap starts at its first fight)'))
  if (!unboundIsOpen(player.server)) {
    player.tell(Text.gray(`Unbound ${unboundWhen()}.`))
  }
  player.tell(Text.gray('/series freeroam: your main team, no level cap steps · /series radicalred: back to Radical Red'))
  player.tell(Text.gray('Switching never loses progress in any of them.'))
}

function runBunSwitch(player, series) {
  let s = runBunState(player)
  if (!s.finishedRadicalRed) {
    player.tell(Text.red('Space, Apocalypse, Unbound and freeroam open once you\'ve finished Radical Red.'))
    return 0
  }
  if (series == 'unbound' && !unboundIsOpen(player.server)) {
    player.tell(Text.gold(`Unbound ${unboundWhen()}. `).append(Text.gray(
      `Everyone starts together, so get a fresh team ready: its level cap starts at ${unboundFirstCap()}.`)))
    return 0
  }
  if (s.series == series) {
    player.tell(Text.gray(`You're already in ${RUNBUN_SERIES[series]}.`))
    return 0
  }
  runBunSaveProgress(player, s.data)
  s.data.setCurrentSeries(series, true)
  runBunRestoreProgress(player, s.data, series)
  // Keeping progress also keeps RCT's "current series completed" flag, and RCT only records a completion while that
  // flag is off, so a player arriving from finished Radical Red would never complete Space. removeProgressDefeat
  // clears the flag when the current series isn't complete, and removes nothing for an id that isn't in it.
  s.data.removeProgressDefeat('campfiremons_runbun_resync')
  let cap = s.state.getLevelCap()
  let note = series == 'freeroam' ? 'No level cap steps, so your main team can battle anyone.'
    : series == 'radicalred' ? ''
    : 'Trainers won\'t battle a team above your level cap, and Pokémon above it gain no EXP.'
  player.tell(Text.gold(`You're now in ${RUNBUN_SERIES[series]}`).append(Text.gray(`: level cap ${cap}. ${note}`)))
  return 1
}

ServerEvents.commandRegistry(event => {
  let Commands = event.commands
  let cmd = Commands.literal('series').executes(ctx => {
    try { runBunStatus(ctx.source.playerOrException) } catch (e) { console.error('[campfiremons] /series: ' + e) }
    return 1
  })
  Object.keys(RUNBUN_SERIES).forEach(series => {
    cmd = cmd.then(Commands.literal(series).executes(ctx => {
      try {
        return runBunSwitch(ctx.source.playerOrException, series)
      } catch (e) {
        console.error('[campfiremons] /series ' + series + ': ' + e)
        ctx.source.playerOrException.tell(Text.red('That didn\'t work; tell an admin.'))
        return 0
      }
    }))
  })
  cmd = cmd.then(Commands.literal('open').requires(source => source.hasPermission(2))
    .then(Commands.literal('unbound').executes(ctx => {
      let server = ctx.source.server
      if (unboundIsOpen(server)) {
        ctx.source.sendSystemMessage(Text.gray('Unbound is already open.'))
        return 0
      }
      server.persistentData.putBoolean(UNBOUND_OPENED_EARLY, true)
      console.info('[campfiremons] Unbound opened early by ' + ctx.source.textName)
      ctx.source.sendSystemMessage(Text.gray('Unbound is open; everyone online is told in a few seconds.'))
      return 1
    })))
  event.register(cmd)
})

// One line when a player joins: when Unbound opens, or (for a while after) that it has, for a Champion who hasn't
// started it. A few seconds in, so it lands below the join messages.
PlayerEvents.loggedIn(event => {
  let server = event.server
  let uuid = event.player.uuid
  server.scheduleInTicks(100, () => {
    try {
      let player = server.getPlayerList().getPlayer(uuid)
      if (player) unboundJoinLine(player)
    } catch (e) {
      console.error('[campfiremons] Unbound join line: ' + e)
    }
  })
})

function unboundJoinLine(player) {
  let s = runBunState(player)
  if (!unboundIsOpen(player.server)) {
    if (UNBOUND_OPENS == null) return // no date yet: nothing to say on every join
    player.tell(Text.gold('Season 2').append(Text.gray(`: the Unbound league opens ${UNBOUND_OPENS_TEXT} ` +
      `(in ${unboundCountdown()}). ` + (s.finishedRadicalRed
      ? `Everyone starts together on a fresh team (level cap ${unboundFirstCap()}): /series unbound once it opens.`
      : 'It opens to Champions: finish Radical Red before then to start with everyone.'))))
    return
  }
  let openedAt = Number(player.server.persistentData.getLong(UNBOUND_OPENED_AT))
  if (openedAt > 0 && Date.now() > openedAt + UNBOUND_REMINDER_DAYS * 86400000) return
  if (!s.finishedRadicalRed || s.series == 'unbound') return
  if (runBunSaved(player.persistentData.getCompound(CAMPFIREMONS_SERIES_PROGRESS), 'unbound').length > 0) return
  player.tell(Text.gold('Season 2').append(Text.gray(': the Unbound league is open. /series unbound starts it, on a ' +
    `fresh team (level cap ${unboundFirstCap()}); the quest book's Unbound chapter has every fight.`)))
}

// The reminders and the opening itself, each once (checked every 10 seconds): a /say line, in game and on Discord,
// and for the opening a title for everyone online
let unboundTicks = 0
ServerEvents.tick(event => {
  if (++unboundTicks % 200 != 0) return
  let server = event.server
  let data = server.persistentData
  if (data.getBoolean(UNBOUND_ANNOUNCED)) return
  if (unboundIsOpen(server)) {
    data.putBoolean(UNBOUND_ANNOUNCED, true)
    data.putLong(UNBOUND_OPENED_AT, Date.now())
    console.info('[campfiremons] Unbound is open: announced')
    server.runCommandSilent('title @a subtitle {"text":"/series unbound to begin","color":"gray"}')
    server.runCommandSilent('title @a title {"text":"Unbound is open","color":"gold"}')
    server.runCommandSilent('say Season 2: the Unbound league is open! Champions: /series unbound starts it, on a ' +
      `fresh team (level cap ${unboundFirstCap()}). The quest book's Unbound chapter has every fight.`)
    return
  }
  if (UNBOUND_OPENS == null) return
  let now = Date.now()
  UNBOUND_REMINDERS.forEach(reminder => {
    let due = UNBOUND_OPENS - reminder[0] * 60000
    if (now < due || data.getBoolean(UNBOUND_REMINDED + reminder[0])) return
    data.putBoolean(UNBOUND_REMINDED + reminder[0], true)
    if (now - due > UNBOUND_REMINDER_WINDOW * 60000) return // the server was off at the time: too late to say it
    console.info('[campfiremons] Unbound reminder: ' + reminder[1])
    server.runCommandSilent(`say Season 2: the Unbound league opens in ${reminder[1]}, ${UNBOUND_OPENS_TEXT}. ` +
      'Champions start together with /series unbound, on fresh teams.')
  })
})
