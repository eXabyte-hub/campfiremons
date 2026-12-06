// /series: switch yourself between the post-game Run & Bun series, freeroam and Radical Red [asked for on 2026-12-04].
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
//   /series freeroam       no level cap steps (100)        /series radicalred   back to Radical Red

const $RunBunRCT = Java.loadClass('com.gitlab.srcmc.rctmod.api.RCTMod')
const $RunBunPlayerState = Java.loadClass('com.gitlab.srcmc.rctmod.api.data.sync.PlayerState')

const RUNBUN_SERIES = {
  space: 'Space', apocalypse: 'Apocalypse', freeroam: 'freeroam', radicalred: 'Radical Red'
}

// The series with trainers whose progress /series keeps (freeroam has none of its own)
const RUNBUN_TRAINER_SERIES = ['radicalred', 'space', 'apocalypse']
const CAMPFIREMONS_SERIES_PROGRESS = 'campfiremonsSeriesProgress'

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
    player.tell(Text.gray('Space, Apocalypse and freeroam open once you\'ve finished Radical Red.'))
    return
  }
  player.tell(Text.gray('/series space, /series apocalypse: start or carry on a series (a fresh team: its level cap ' +
    'starts at its first fight)'))
  player.tell(Text.gray('/series freeroam: your main team, no level cap steps · /series radicalred: back to Radical Red'))
  player.tell(Text.gray('Switching never loses progress in any of them.'))
}

function runBunSwitch(player, series) {
  let s = runBunState(player)
  if (!s.finishedRadicalRed) {
    player.tell(Text.red('Space, Apocalypse and freeroam open once you\'ve finished Radical Red.'))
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
  event.register(cmd)
})
