---
"syntro-skills": minor
---

`/correct` has a one-correction mode. Give it the mistake (`/correct <the correction>`), or run it right after you corrected an agent, and it turns that one mistake into a check in the same session, without a sweep. It also says how to freeze old violations with a ratchet: count with the linter or the AST, commit a baseline, fail CI when a count goes up, and lower the baseline in the same change that removes a violation. Two new rules: put hooks and checks in the repo and in CI, not on one laptop; and delete comments that justify a shortcut.
