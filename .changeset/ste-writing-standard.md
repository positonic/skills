---
"syntro-skills": minor
---

New skill `/ste`: one writing standard for tickets, PR bodies, PRDs, pages and reports, based on ASD-STE100 Simplified Technical English. It reads the team's terms from the `**Terms file**` line in `docs/agents/domain.md`. Its script `check_terms.py` lists words to avoid and sentences over 25 words. `/to-prd`, `/to-robo-prd`, `/to-tickets`, `/to-expo`, `/to-bug`, `/code-review`, `/ship-ticket` and `/ship-this` now write with it.
