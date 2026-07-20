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

Scheduled tasks and plugins default to maximum 20% image visibility. Pull requests and sites require independent visibility decisions. In this personal convention, “the other two utility pages” means Scheduled tasks and Plugins; preserve their maximum 20% setting without asking the user to name them again. Remove the fading overlay for 100% visibility. Treat PNG source alpha and CSS overlay opacity as separate values: 100% changes the CSS fading layer, not the PNG source alpha.
