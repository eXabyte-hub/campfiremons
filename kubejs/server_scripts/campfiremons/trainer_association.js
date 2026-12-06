// RCT's Trainer Association villager is closed [decided 2026-12-06]: it switches trainer series by trade, and its
// "start" trades (every series offer except pausing into freeroam and continuing back out of it) call RCT's
// setCurrentSeries(series, false), which clears every beaten trainer in every series, Radical Red's included. A player
// part-way through Radical Red who started Unbound or BDSP there would lose their level cap progress, and a post-game
// player their Space and Apocalypse progress. /series (run_and_bun_series.js) does the switches the pack supports
// without that. Its other trades are a few emerald offers, and Trainer Cards are craftable.
ItemEvents.entityInteracted(event => {
  if (String(event.target.type) != 'rctmod:trainer_association') return
  if (String(event.hand) == 'MAIN_HAND') {
    event.player.tell(Text.gold('The Trainer Association is closed. ').append(Text.gray(
      'Its series trades would wipe your trainer progress. Once you\'ve finished Radical Red, use /series to switch ' +
      'series: it keeps your progress in all of them.')))
  }
  event.cancel()
})
