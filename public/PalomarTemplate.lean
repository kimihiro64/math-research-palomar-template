import PalomarTemplate.Assembly.ResearchMode
import PalomarTemplate.Mathlib

/-!
# Public library root

This module exports the project's proof development. In a new child it exposes
only the project-specific research placeholder until the real proof surface is
installed. It also exports the separately audited Mathlib candidate facade. The
child generator renames both to the configured Lean namespace.
-/
