---
"syntro-skills": minor
---

`/orchestrate-feature` moves from `in-progress/` to `engineering/`. Run `/orchestrate-feature <feature> --from build` to build a feature's tickets with one fresh agent per unblocked ticket, each in its own worktree, in waves as blockers merge. Each ticket still gets its own branch and PR. Before the first wave it can spawn one exploration agent that saves notes outside the repo for every build agent to read.

`/to-tickets` now gives both ways to build before its execution prompt: the orchestrator, or pasting the prompt by hand. `ask-matt` and `EXPONENTIAL-TEAM.md` describe both. The by-hand path is unchanged.
