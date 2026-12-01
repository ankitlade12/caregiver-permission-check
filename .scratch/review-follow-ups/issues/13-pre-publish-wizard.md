# 13: Pre-publish wizard

**What to build:** A guided script that walks the human through the steps only they can take: create the public GitHub repository with the `relate` topic, push, upload the video so it plays without a login, submit on Devpost, and confirm team eligibility. Before the push, it checks for leftover tool blocks and secrets.

**Blocked by:** 12

**Status:** ready-for-human

- [x] The wizard stops at each human step with a clear instruction.
- [ ] The entry is published: the repository is public, the video is uploaded and linked from the README, and the entry is submitted on Devpost.
- [x] Before pushing, it checks every commit for memory-tool blocks and anything that looks like a secret, and checks that no scratch files or tool folders are tracked.

## Comments

Closed by "Add the pre-publish wizard". The user approved the eight stages and chose to commit the script. As the wizard skill directs, it was traced statically rather than run end to end. Its stage-1 checks were run read-only against the repository and all pass, including with the wizard itself tracked.

Reopened after the final code review. The first criterion had been ticked although the wizard was only traced, so it is now split: the traced part is done, and the end-to-end run is the team's. The memory-block check searched only the working tree, while pushing main publishes its history; it now searches every commit. Four early commits had a block in AGENTS.md reading only "No previous sessions found"; at the user's request, history was rewritten without it before the first push. The wizard no longer repeats the video's length or the README's exact link line.

At the user's request, the repository then went up to GitHub as private, with the topic `relate`, and main was pushed. Judges can see only public repositories, so the wizard now offers to make an existing private repository public. Still the team's: run the wizard end to end, which makes the repository public, links the uploaded video, confirms eligibility and submits on Devpost.

On December 1, at the user's request, the steps are being done directly instead of through the wizard, so the open criterion now names the outcome. The stage-1 checks passed again, the repository was made public with the topic `relate` (it opens signed out), and the team confirmed every member is eligible. The Devpost text and gallery images are prepared. Still the team's: upload the video to YouTube, link it from the README, and submit on Devpost by December 11, 6:00 p.m. Pacific.
