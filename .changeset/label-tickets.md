---
"syntro-skills": minor
---

`/to-expo` and `/to-bug` now set a ticket's repo and topic labels, plus a Pillar when one fits, from the workspace's label rubric (a `Label rubric` line in `docs/agents/issue-tracker.md`), in one write, and read them back. Without a rubric they set Pillars only, as before, and say so.

New `/label-tickets` skill. It finds open Exponential tickets with no repo label, adds the labels that are clear-cut (a Pillar only where one fits), and lists the rest for a human. It never removes a label, and it has a dry-run mode.
