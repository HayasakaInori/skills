# QQ2007-level full-skin coverage

Treat a QQ2007-level full skin as **native structure plus high-density CSS and image replacement**. Preserve Codex DOM, layout logic, interaction, keyboard behavior, accessibility, and responsive behavior while giving every visible route and state one coherent visual system. This is the CodeDrobe route, not a promise that Dream Skin's continuous wallpaper engine replaces every component.

## Freeze scope before editing

Freeze a baseline before editing: source commit or dirty-state boundary, active manifest, installed package hash, current assets, and one fresh screenshot or DOM snapshot for each in-scope route. Keep user changes outside that boundary untouched.

Create a coverage ledger with `native`, `partial`, `themed`, or `not rendered` for:

- app shell, title bar, sidebar, account row, task rows, pin/archive actions;
- home, new task, project controls, launch cards, recent items;
- conversation, composer, queued preview, attachments, references, tool activity, output panels;
- Pull Requests, Sites, Scheduled tasks, and Plugins, including their internal filters, cards, buttons, status rows, empty states, and detail views;
- source/file tree, file preview, diff, review actions, and output artifacts;
- menus, command palette, popovers, model and permission selectors, tooltips, toasts, dialogs, and form controls;
- loading, empty, error, permission, offline, disabled, selected, hover, focus-visible, expanded, and collapsed states;
- narrow windows, long text, zoom, reduced motion, and horizontal-overflow behavior.

Do not infer coverage from a themed outer shell. A route is only themed when its visible internal headers, bodies, controls, separators, transient states, and focus behavior have fresh evidence.

## Selector containment

Capture a fresh DOM snapshot on the real route before writing selectors. Host-scope to Codex, mode-scope to the requested light or dark renderer, and prefer page/component evidence over broad ARIA roles or utility classes.

- Exclude invisible drag-and-drop announcers such as ids beginning with `DndLiveRegion-`, plus hidden, `aria-hidden`, data-state-hidden, and known DnD live-region nodes, from generic status styling.
- Scope `[role="separator"]` to proven menu, listbox, or dialog separators; do not style column-resize handles as decorative dividers.
- Separate checkbox and radio styling from generic text inputs. Do not apply text-field dimensions, padding, backgrounds, or appearance resets to native checkbox, radio, switch, or combobox controls.
- Treat current utility classes and child ordering as evidence, not public APIs. Add a contract for every selector whose correctness depends on current DOM structure.

Keep semantic colors stable across the visual system: red for error or delete, orange for warning, green for success or add, and purple for running. For a light theme, use readable light plum, lavender, and pink surfaces rather than merely darkening every semantic color.

## Embedded search and command fields

Make an embedded search field belong to its toolbar or panel. At rest, use a transparent background and no independent solid rectangle. Hover and focus may add a subtle inset plum or pink lower edge and inner glow, but must not change the control's measured size or move adjacent content.

When a double or triple frame appears, inspect all contributing layers: the input border, focus outline or shadow, and parent `:focus-within` treatment. Record the live computed border, background, outline, and shadow for the input and its parent. Remove only the duplicate theme rings; do not cover the control with an overlay or disable all focus indication.

Generic input selectors must exclude route-specific search ids and native checkbox, radio, switch, and combobox controls. Check selector specificity: a long generic selector with many `:not(...)` clauses can outrank a dedicated search rule. Give the dedicated rule and its `forced-colors` counterpart sufficient specificity without broad `!important` use.

In `forced-colors`, expose a visible keyboard focus indicator such as a solid `Highlight` outline with stable offset. The normal themed ring may disappear, but keyboard focus must remain discoverable and geometry must not shift.

## Repair and review boundary

Fix the observed control, route, and state. Do not compensate for a wrong asset or selector by moving unrelated layout layers. After implementation, re-read broad selectors for hidden live regions, resize handles, native controls, and opposite-mode leakage before packaging.
