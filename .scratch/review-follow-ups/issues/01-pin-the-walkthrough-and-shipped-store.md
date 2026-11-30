# 01: Pin the walkthrough and the shipped store

**What to build:** The test suite fails whenever the shipped graph drifts from the seed, or when any of the ten rows changes status during the README walkthrough. Later refactors then cannot silently change an answer.

**Blocked by:** None (can start immediately)

**Status:** closed

- [x] A test compares every node, relationship and property in a copy of the shipped store with a freshly seeded store.
- [x] A test replays the walkthrough (starting records, Maya unavailable, Elena's Medicare authorization ended November 23) and checks all ten statuses and the headline count at each step, matching the README's expected-results table.
- [x] The future-preference test fails if marking Maya unavailable does nothing.
- [x] The test named for a "pristine" fixture checks what its name says, or is renamed to what it checks.
- [x] Moving the VA disclosure form to another person leaves claims representation and payments unchanged, as consolidated-review ticket 3 asks.
- [x] Moving the Medicare authorization to another person moves coverage with it, as consolidated-review ticket 2 asks.

## Comments

Closed by the commit "Pin the README walkthrough and the shipped store". The walkthrough test also replays the demo after a reset and checks that the command-line inspect output matches the page, as consolidated-review ticket 5 asks. Each new test was checked by breaking the behaviour it pins and watching it fail.
