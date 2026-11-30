# 01: Pin the walkthrough and the shipped store

**What to build:** The test suite fails whenever the shipped graph drifts from the seed, or when any of the ten rows changes status during the README walkthrough. Later refactors then cannot silently change an answer.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] A test compares every node, relationship and property in a copy of the shipped store with a freshly seeded store.
- [ ] A test replays the walkthrough (starting records, Maya unavailable, Elena's Medicare authorization ended November 23) and checks all ten statuses and the headline count at each step, matching the README's expected-results table.
- [ ] The future-preference test fails if marking Maya unavailable does nothing.
- [ ] The test named for a "pristine" fixture checks what its name says, or is renamed to what it checks.
- [ ] Moving the VA disclosure form to another person leaves claims representation and payments unchanged, as consolidated-review ticket 3 asks.
- [ ] Moving the Medicare authorization to another person moves coverage with it, as consolidated-review ticket 2 asks.
