---
id: laws-law-review
name: Review the pull request against the laws
states:
  - review
---
Check <id>'s prior verdict before starting a pass. `NO MAJOR FINDINGS` or no accepted majors ends review of this work, even after edits or handoff. Otherwise re-review only substantial fixes to accepted majors that need independent verification.

For new work run `/laws:law-review <pr> <pass>`. Count from 1 across commits and agents. Fix concrete bugs in scope even if the fix adds code. On passes 1–2, weigh other improvements against their cost. From pass 3, bug fixes only. Batch fixes, test affected behavior and move on.
