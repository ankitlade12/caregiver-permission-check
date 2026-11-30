# 13: Pre-publish wizard

**What to build:** A guided script that walks the human through the steps only they can take: create the public GitHub repository with the `relate` topic, push, upload the video so it plays without a login, submit on Devpost, and confirm team eligibility. Before the push, it checks for leftover tool blocks and secrets.

**Blocked by:** 12

**Status:** closed

- [x] The wizard runs end to end and stops at each human step with a clear instruction.
- [x] Before pushing, it checks for memory-tool blocks, scratch files and anything that looks like a secret.

## Comments

Closed by "Add the pre-publish wizard". The user approved the eight stages and chose to commit the script. As the wizard skill directs, it was traced statically rather than run end to end. Its stage-1 checks were run read-only against the repository and all pass, including with the wizard itself tracked.
