// Everyone gets their own copy of what's on show in Legendary Monuments' structures [asked for on 2026-12-05: "so we can
// all do them"]. Its key items (the Regi golem ingots in the Snowpoint Temple, the Mind Plate in Hoopa's pyramid, the
// Arceus memories, Mystery Dungeon gems and plates...) sit in Cobblemon display cases, filled in the structure files,
// not chests with a loot table, so Lootr (which shares out loot-table containers) can't help: the first player to
// right-click a case took its item for good. This works at runtime rather than through overrides of its structure
// files, so it also covers the structures already in the world, not only ones generated afterwards.
//
// A right-click on a display case that holds something and stands inside a Legendary Monuments structure gives that
// player a copy and leaves the original on show; each player gets each case once (remembered on the player). Breaking
// one is refused for players who aren't in creative, so nobody takes the original that way. Cases outside those
// structures, and empty ones (including any already emptied before this), work as Cobblemon made them.

const $CaseRegistries = Java.loadClass('net.minecraft.core.registries.Registries')

const CASE_CLAIMS_KEY = 'campfiremonsMonumentCases'
const WITH_PIECE_AT = 'getStructureWithPieceAt(net.minecraft.core.BlockPos,net.minecraft.world.level.levelgen.structure.Structure)'

// Whether pos is inside a piece of a Legendary Monuments structure
function inMonument(level, pos) {
  let structures = level.registryAccess().registryOrThrow($CaseRegistries.STRUCTURE)
  let manager = level.structureManager()
  let found = false
  manager.getAllStructuresAt(pos).keySet().forEach(structure => {
    if (found) return
    let id = structures.getKey(structure)
    // getStructureWithPieceAt is overloaded (Structure, TagKey, HolderSet...): Rhino can't pick, so name the Structure one
    if (id && String(id.namespace) == 'legendarymonuments'
      && manager[WITH_PIECE_AT](pos, structure).isValid()) found = true
  })
  return found
}

function caseClaimKey(level, pos) {
  return `${level.dimension}|${pos.x}|${pos.y}|${pos.z}`
}

// The case's item if it's a monument case with something in it, else null
function monumentCaseItem(level, pos) {
  let entity = level.getBlockEntity(pos)
  if (!entity || !entity.getStack) return null
  let stack = entity.getStack()
  if (stack.isEmpty() || !inMonument(level, pos)) return null
  return stack
}

// Gives the player their copy if they haven't had one from this case. Returns 'given', 'already' or null (not ours).
function claimMonumentCase(player, level, pos) {
  let stack = monumentCaseItem(level, pos)
  if (!stack) return null
  let claims = player.persistentData.getCompound(CASE_CLAIMS_KEY)
  let key = caseClaimKey(level, pos)
  if (claims.getBoolean(key)) return 'already'
  claims.putBoolean(key, true)
  player.persistentData.put(CASE_CLAIMS_KEY, claims)
  player.give(stack.copy())
  return 'given'
}

BlockEvents.rightClicked('cobblemon:display_case', event => {
  try {
    if (String(event.hand) != 'MAIN_HAND') return
    let result = claimMonumentCase(event.player, event.level, event.block.pos)
    if (!result) return
    event.player.setStatusMessage(result == 'given'
      ? Text.gold('You took your own copy. ').append(Text.gray('Everyone else can take one too.'))
      : Text.gray("You've already taken this one. Everyone gets one each."))
    event.cancel()
  } catch (e) {
    console.error('[campfiremons] monument display case: ' + e)
  }
})

BlockEvents.broken('cobblemon:display_case', event => {
  try {
    if (event.player.isCreative() || !monumentCaseItem(event.level, event.block.pos)) return
    event.player.setStatusMessage(Text.gray('Right-click it instead: everyone gets their own copy of what\'s inside.'))
    event.cancel()
  } catch (e) {
    console.error('[campfiremons] monument display case: ' + e)
  }
})
