# 08: Put errors next to their cause

**What to build:** Errors appear beside the control that caused them and disappear once the problem is gone. Saving gives visible confirmation.

**Blocked by:** 05

**Status:** closed

- [x] A failed availability change shows its error in the people panel.
- [x] A successful save, reset or reload clears every stale error.
- [x] Saving shows a visible confirmation, not only a screen-reader announcement.

## Comments

Closed by the commit "Put errors next to their cause". Verified in headless Chromium by forcing stale-revision conflicts on a toggle and on a reset, then repeating each successfully.
