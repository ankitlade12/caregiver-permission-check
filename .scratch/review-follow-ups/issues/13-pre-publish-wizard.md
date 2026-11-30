# 13: Pre-publish wizard

**What to build:** A guided script that walks the human through the steps only they can take: create the public GitHub repository with the `relate` topic, push, upload the video so it plays without a login, submit on Devpost, and confirm team eligibility. Before the push, it checks for leftover tool blocks and secrets.

**Blocked by:** 12

**Status:** ready-for-agent

- [ ] The wizard runs end to end and stops at each human step with a clear instruction.
- [ ] Before pushing, it checks for memory-tool blocks, scratch files and anything that looks like a secret.
