// /series: switch yourself between the post-game Run & Bun series, freeroam and Radical Red [asked for on 2026-12-04].
// Space and Apocalypse (startup data from tools/import_astro_trainers.py) are post-game: only a player whose RCT
// completed-series record has Radical Red can switch (freeroam's cap is 100, so before that it would skip the level
// caps). RCT's own switch (`/rctmod player set series`, ops only) clears the player's beaten-trainer list unless it
// goes into or back out of freeroam; this one calls TrainerPlayerData.setCurrentSeries(series, true), which keeps it,
// so every series' progress survives any number of switches. Each series' level cap still comes from its own fights
// (RCT: the next unbeaten key trainer of the current series), so Space starts at 15 however far Radical Red got.
//
//   /series                status and help
//   /series space          start or resume Space          /series apocalypse   start or resume Apocalypse
//   /series freeroam       no level cap steps (100)        /series radicalred   back to Radical Red

const $RunBunRCT = Java.loadClass('com.gitlab.srcmc.rctmod.api.RCTMod')
const $RunBunPlayerState = Java.loadClass('com.gitlab.srcmc.rctmod.api.data.sync.PlayerState')

const RUNBUN_SERIES = {
  space: 'Space', apocalypse: 'Apocalypse', freeroam: 'freeroam', radicalred: 'Radical Red'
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
  s.data.setCurrentSeries(series, true)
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
