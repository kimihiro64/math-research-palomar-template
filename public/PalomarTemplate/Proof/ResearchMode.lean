import PalomarTemplate.Helpers.ResearchMode

/-!
# Research-mode proof wiring

No headline mathematical proof is advertised from this module.
-/

namespace PalomarTemplate

/-- Proof-side wiring for the explicitly temporary research placeholder. -/
theorem researchPlaceholderProof : FormalizationTargetPending := by
  exact formalizationTargetPending

end PalomarTemplate
