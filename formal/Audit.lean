import Policy
import Lean.Elab.Command
import Lean.Util.CollectAxioms

open Lean Penalty

-- Fail the build if a result acquires a dependency outside the standard basis.
run_cmd do
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  let results := [``legal_iff_order, ``physicalDepths, ``sharpFamily, ``physicalUnbounded,
                 ``exactDepths, ``family, ``unbounded, ``Replay.intended, ``Replay.replay,
                 ``Replay.inDeck, ``Replay.noCollision, ``Replay.boundary]
  for result in results do
    for dep in ← collectAxioms result do
      unless allowed.contains dep do
        throwError "{result} uses an unexpected axiom {dep}"
  logInfo m!"Audited {results.length} card theorem dependencies"
