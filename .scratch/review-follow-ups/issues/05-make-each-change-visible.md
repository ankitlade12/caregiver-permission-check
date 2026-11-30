# 05: Make each change visible

**What to build:** After a toggle or an edit, the family sees which rows changed and which tasks now have gaps, without scrolling or rereading all ten rows.

**Blocked by:** 03

**Status:** closed

- [x] Rows that changed are marked until the next change.
- [x] The coverage line names each gap as a link to its row.
- [x] The screen-reader announcement names the tasks that changed.
- [x] The availability panel stays in view on wide screens.
- [x] Planning and scenario rows have their own badges, distinct from current coverage.

## Comments

Closed by the commit "Make each change visible". The critique's two isolated assessments, run on November 30, stood in for the layout command's assessment pair. Verified in headless Chromium at 1440×900 and 390×844 with Maya unavailable. The layout-scoped detector scan is clean.
