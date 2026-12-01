# 09: Phone and accessibility pass

**What to build:** The page works comfortably on a phone and meets WCAG AA for contrast, focus and target size.

**Blocked by:** 05, 06, 07, 08

**Status:** closed

- [x] On phones, Why?, source links and Reset have tap targets of at least 44px.
- [x] The font stack names only fonts the page actually loads.
- [x] Control borders reach 3:1 contrast, and the skip link's focus ring is visible on the header.
- [x] Keyboard focus order is deliberate, and an open Why? panel is shown by more than bold text.
- [x] "1-800-MEDICARE" and the demo label no longer break awkwardly.

## Comments

Closed by the commit "Phone and accessibility pass". Focus order is kept deliberately: the availability controls come first because the task starts there, the phone layout shows them first, and "Skip to task results" lets keyboard users go straight to the results. The detector's two remaining warnings are accepted:
- cream-palette: the paper colour is the binder's deliberate identity.
- overused-font: Helvetica Neue is the font the page always rendered, and Impeccable's Operate guidance allows familiar system fonts for app screens.

Self-hosting Source Sans 3, the font the original stylesheet named, is an open option for the user.

Correction, after the final code review: the 44px criterion was ticked while three kinds of source link still measured 16 to 39px on phones: the Why? source list, the near-miss source in Why?, and the near-miss source on the row. The commit "Give every source link a 44px target on phones" fixed them; a scripted check now finds no visible link or button under 44px at 390px wide.
