# Codex surface matrix

Plan only the surfaces in scope, then verify every changed surface:

- application shell and sidebar;
- home and new task;
- conversation and composer;
- pull requests;
- sites;
- scheduled tasks;
- plugins;
- menus, popovers, and dialogs;
- file previews and diffs.

Use native CSS for layout, focus, spacing, readability, and alignment. Use named images for artwork.

## Sprite-cell geometry

Equal CSS slot rectangles do not prove that the visible artwork is centered. A
fixed `18x18` or `22x22` slot can still display a shifted icon when the
non-transparent pixels are off-center inside the selected sprite cell.

For every generated multi-cell sprite:

1. Test the final manifest-bound RGBA asset, not only an intermediate board.
2. Divide the image into its exact conceptual grid and measure the alpha bounding box inside every conceptual sprite cell. Require every cell to be
   non-empty, keep both normalized center coordinates within `0.08` of `0.5`,
   and retain at least `0.04` transparent safety margin at every cell edge.
3. Render a contact-sheet preview at the real consumer size, normally `18px`
   or `22px` per cell, and inspect it for apparent weight and adjacent-cell
   bleed.
4. Confirm the live CSS slots still share the intended rectangle and baseline.

Use built-in image editing for the creative asset pass. If it preserves
board-wide optical spacing instead of the exact grid, a deterministic
layout-only post-process may isolate each complete generated silhouette and
re-center its unchanged alpha bounds in the assigned cell. Preserve cell order,
record any discarded stray component, and do not redesign accepted icons.

Do not repair source-cell drift with per-consumer CSS `background-position` compensation. It is brittle across consumers and can expose neighboring cells.
Keep the prior sprite, exact built-in prompt, generated or chroma-key source,
final asset, small-size preview, and per-cell geometry report as rollback and
provenance evidence.

## Compact native controls and transient previews

Treat queued or follow-up preview bars as compact native controls, not conversation prose. Apply the same boundary to activity chips, status rows, and composer-adjacent actions. Do not let broad conversation typography selectors change their line height, margins, overflow, or fixed-height geometry.

When compact text is vertically clipped, capture the live DOM while the control is present. Compare the wrapper rectangle and computed metrics with its first rendered child, including `height`, `line-height`, and `overflow`. A 16px single-line wrapper containing a 26.88px paragraph after a `1.68` prose line-height rule is typography leakage, not proof of composer overlap.

Scope the repair to the exact observed control. If its wrapper already carries the correct native metric, restore the child with `line-height: inherit`; use a narrowly scoped `!important` only when overriding an existing important prose rule. Preserve the intended conversation-body line height. Treat utility classes such as `.line-clamp-1.max-h-lh` as current DOM evidence rather than a stable API, and take a fresh snapshot after Codex updates.

Do not change composer height, overflow, or layer position without rectangle evidence of a geometry defect. Add a contract that requires the precise reset and rejects a broader sticky-area or composer selector.

### Composer surface ownership

When a Composer or queued preview shows a nested white frame, inspect four separate layers: the full-width sticky host, the actual compact queued card, `.composer-surface-chrome`, and its `.ProseMirror` or contenteditable editor. Record each layer's rectangle plus computed border, radius, background, shadow, and overflow before deciding which layer owns the surface.

Do not group an ID-heavy input branch with `textarea` or `[contenteditable="true"]` inside the same `:is()`. The most specific branch can raise the whole selector's specificity and make a generic editor background outrank a dedicated Composer rule. Split the selector into comma-separated rules or deliberately lower generic specificity with `:where()`, then keep the dedicated Composer override host- and surface-scoped.

Keep `.composer-surface-chrome` as the single painted Composer shell. Reset only the nested editor border, radius, background, and shadow. Preserve its text color, caret, focus visibility, dimensions, and normal prose behavior.

For a queued preview, compare the sticky host width with the compact card width. Keep the full-width sticky host transparent, borderless, and shadowless. Apply the themed surface only to the observed compact card. Do not turn a `:has()` state hook on the full-width host into a full-strip decorative layer, and do not compensate by resizing or repositioning the Composer.

Add a focused contract that rejects an independently painted nested editor, an opaque full-width queue host, and a geometry change to either the queue or Composer.

Scheduled tasks and plugins default to maximum 20% image visibility. Pull requests and sites require independent visibility decisions. In this personal convention, “the other two utility pages” means Scheduled tasks and Plugins; preserve their maximum 20% setting without asking the user to name them again. Remove the fading overlay for 100% visibility. Treat PNG source alpha and CSS overlay opacity as separate values: 100% changes the CSS fading layer, not the PNG source alpha.
