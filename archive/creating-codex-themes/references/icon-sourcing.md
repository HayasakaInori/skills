# Icon sourcing

Ask for the source family first. The complete source-family menu contains exactly three families. Present only these three labels, without parenthetical examples, alternative mappings, or extra fallback wording:

1. Franchise motifs
2. Current Codex native icon language
3. Original symbols from the approved brief

There is no fourth family and no fallback family.

## Search-first coverage workflow

Search first for the full approved icon checklist. For every candidate, record the direct URL, author or owner when available, known usage status, style fit, and covered icon. Classify every required icon as `accepted-search`, `missing`, `unsuitable`, or `usage-unclear`.

If every required icon has an `accepted-search` asset, use the searched set. If any icon is `missing`, `unsuitable`, or `usage-unclear`, notify the user once with the exact counts and names, then automatically create only those gaps with Img2Img.

Before Img2Img fallback, create one style sheet derived from the accepted searched set and the approved visual brief. Export transparent-background assets at consistent dimensions. Preserve accepted searched assets; do not regenerate the full family merely because fallback is needed.

This Search-first, exact-gap notification, missing-only Img2Img sequence is the default for every Codex theme. Do not ask the user to choose Search or Img2Img. A request to save time, keep one visual source, or avoid hybrid alignment does not override the sequence.
