# Compact icons and summary panels

Use this contract for `18px` and `22px` symbols and for the output/summary side panel.

## Small-symbol visual language

Design for the final consumer size, not the source canvas. Use:

- a bold graphite outline;
- one centered silhouette;
- two or three flat colors;
- subject occupancy around 70–78% of the cell;
- at most one major internal line.

Avoid micro-facets, tiny gems, dust, detached fragments, filigree, glow rings, gradients, reflections, and soft shadows. They disappear or turn into noise at `18px`. Match the legibility and weight of the accepted New Task and Pull Requests symbols rather than a detailed illustration.

Preserve sprite order and accepted cells. When review finds a specific semantic miss, use one focused correction pass: for example, a branch needs two unmistakable round endpoints, a plugin needs a clear two-prong plug, and a crown should integrate one pulse rather than detached arcs. Reinspect both `18px` and `22px` previews after the correction.

## Summary-panel geometry

Theme every visible panel layer: outer shell, each section header, section body, row surface, separators, controls, and focus state. A themed shell around native-colored interiors is partial coverage.

Distinguish slot types before applying fixed widths:

- A fixed single-icon slot may use the shared `18px` geometry.
- A compound status slot that contains multiple agent/service marks, a count, or state text must expand to its measured content width. Start the following text after that width and confirm there is no overlap.

Do not classify a compound slot by child count. A one-agent state can have one child and still be the same semantic compound slot. Use a stable Codex class, role plus surrounding structure, or another live-proven identity and record the measured geometry.

Give View All its own semantic themed icon. Hide the native chain mark visually only after preserving its slot geometry and accessible label; reuse a simple approved sprite cell when it matches, otherwise create a dedicated compact symbol.

Use an inset lower edge or inner glow for section-toggle focus. Do not add a thick outside frame that changes the apparent button size. Preserve a visible keyboard focus indicator and a forced-colors fallback.

## Expanded and collapsed identity

Do not bind a section's semantic icon to descendant rows that disappear when the section collapses. A content-dependent `:has(...)` selector may look correct while expanded and silently fall back after unmount.

Bind identity to a stable header marker, section attribute, or verified section position. Use positional mapping only after a fresh live DOM capture proves the order, and protect that assumption with a contract. Verify the same icon, alignment, background, and focus behavior in both expanded and collapsed states.

Acceptance requires live computed slot rectangles and one targeted screenshot of the panel. Static CSS inspection or a single expanded-state screenshot is insufficient.
