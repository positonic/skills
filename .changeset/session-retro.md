---
"syntro-skills": minor
---

New `/session-retro` skill, ported from upstream's `retro`. Run it after a session that was harder than it should have been. It reads the session's record and proposes fixes to the agent's environment, most severe first: a navigation pointer, an automated check, a coding standard for `/code-review`, a cheaper tool, wider read access, or a shorter `AGENTS.md`. It proposes only. It hands skill edits to `/reflect` and repeated mechanical mistakes to `/correct`. It is renamed so it does not clash with gstack's `/retro`.
