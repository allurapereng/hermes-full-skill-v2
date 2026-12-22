## Method

1. **Bundle inventory**: list every source the bundle uploaded (paper
   title, citation key, DOI). Call this set `S_bundle`.
2. **Source coverage scan**: for each `S_bundle` item, search the brief
   text for the citation key, DOI, or first-author name. Call any
   bundle item with zero hits "not mentioned". A missing mention is not
   proof of substantive omission, and a mention is not proof of coverage.
3. **Claim attribution scan**: for each declarative claim in the brief
   (sentences ending with a period, containing factual statements),
   identify which source the brief attributes it to. If a claim has no
   attribution, flag as "unattributed; support not yet assessed". Attribution
   alone does not demonstrate source support.
4. **Cross-source contradiction scan**: when two sources are both
   referenced near apparently contradictory claims, flag for passage review.
   Preserve population, conditions and uncertainty before judging conflict.
5. **Generalization scan**: any sentence with phrases like "studies
   show", "all", "always", "consistently" without a specific source
   should be flagged as potential overgeneralization.
6. **Source checks**: prioritize load-bearing / surprising claims and read
   the actual abstract or relevant source sections, with version, quote,
   locator and hashes when available. Mark supported, partial, contradicted
   or unverifiable at the actual evidence level. Inventory all claims in
   the denominator; list those beyond the approved read bound as unassessed.
   An empty claim denominator is unavailable, not a perfect pass.

