# Research paper workflow

The paper is a mathematical account, not a development diary. Its public claims
must be generated from the verified proof graph and source ledger.

Minimum structure:

- concise abstract stating the exact result and limits;
- introduction with significance and credible research audience;
- precise definitions and headline theorem statements;
- source history, attribution, and relationship to prior formalizations;
- proof architecture in mathematically meaningful stages;
- detailed account of new or nonstandard arguments;
- computation/certificate methodology and coverage, when present;
- formalization organization and trust boundary;
- limitations, divergences, automation disclosure, and review status;
- complete bibliography.

Every displayed theorem should map to a proved Lean declaration or be explicitly
labelled informal, conjectural, or evidence-only. Do not let notation drift
between the paper, Challenge, and source definitions. Check endpoints,
strictness, coercions, exceptional ranges, and multiplicity conventions.

Build reproducibly with a fixed source date, fail on undefined references or
citations, inspect the rendered PDF, and review the text against the exact
Challenge declarations before release.
