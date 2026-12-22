---
name: law-review
description: Review a diff, PR, branch or path for concrete bugs and consequential law violations. Pass 3 onward is bug fixes only.
argument-hint: "[<pr#>|<branch>|<path>] [review iteration]"
context: fork
model: opus
---

Review `$ARGUMENTS` or the current diff. The second argument is the pass number.
Count passes on the same work across reviewers and commits. Start at 1 for new work.

## Decide before dispatch

Check prior results first. `NO MAJOR FINDINGS` or no accepted majors ends review of this work, even after edits or handoff. Otherwise re-review only substantial fixes to accepted majors that need independent verification.

- **Passes 1–2.** Find concrete bugs. Include a design, simplicity or user experience issue only when it directly concerns the change and the gain justifies the time, risk and maintenance. Skip speculative hardening and preferences.
- **Pass 3 onward is bug fixes only.** Use only correctness angles A–C. Require a supported input or sequence, the expected behavior and the concrete failure. Omit design, citation, cleanup and style findings, even if labeled major.
- On a follow-up, focus on the substantial fix and affected paths. A bug may require more code. Judge the diagnosis separately from any proposed remedy.

## Before anything - load the laws

Run `/laws:code` (the Skill tool, skill `laws:code`) and read all of it. Every angle
below assumes you hold the laws, their diagnostics, and their token index. If it
will not load, stop and report that - there is no review without the laws
[LAW:no-silent-failure].

## Phase 0 - Gather the diff

Run `git diff @{upstream}...HEAD` (or `git diff main...HEAD` / `git diff HEAD~1`
if there's no upstream) to get the unified diff under review. If there are
uncommitted changes, or the range diff is empty, also run `git diff HEAD` and
include the working-tree changes in scope - the review often runs before the
commit. If a PR number, branch name, or file path was passed as an argument,
review that target instead. Read the range's commit messages too, and the
change's ticket where there is one (`lit show <id>`) for the problem it solves.

Follow callers and dependencies to establish the impact of this change. Exclude
unrelated existing problems. For an explicit audit, the named area defines scope.

## Phase 1 - Find candidates

Run one independent Haiku finder per applicable angle in parallel. Passes 1–2
use the eleven angles below. Pass 3+ uses only A, B and C for concrete bugs.
Give each finder the target, pass number, scope and pass rules above, its angle,
and the instruction to load `laws:code` first. Request `file`, `line`, `summary`
and `failure_scenario` for each supported finding. An empty result is valid.

### Angle A - line-by-line diff scan

Read each hunk and its enclosing function. Which input, state, timing or
platform makes a changed line wrong? Look for inverted conditions,
off-by-one, null/undefined deref, missing `await`, falsy-zero checks,
wrong-variable copy-paste, unescaped regex metachars, an error swallowed or
defaulted past [LAW:no-silent-failure], correctness that depends on which call
runs first [LAW:no-ambient-temporal-coupling].

### Angle B - removed-behavior auditor

For every line the diff DELETES or replaces, name the invariant or behavior it
enforced, then search the new code for where that invariant is re-established.
If you can't find it, that's a candidate: a removed guard, a dropped error
path, a narrowed validation, a deleted test that was covering a real case. The
invariant comes back in exactly one place [LAW:single-enforcer]. Deleting a test
is right only when it asserted structure [LAW:behavior-not-structure].

### Angle C - cross-file tracer

For each function the diff changes, find its callers (Grep for the symbol) and
check whether the change breaks any call site: a new precondition, a changed
return shape, a new exception, a timing/ordering dependency. Also check callees:
does a parallel change in the same PR make a call unsafe? On pass 3+, stop at
concrete breakage. On passes 1–2, a change that forced
edits in unrelated files is a missing seam [LAW:locality-or-seam]; an import
that points upward or closes a loop is [LAW:one-way-deps]; a caller that must
know the callee's setup ritual is [LAW:composability].

### Law sweep

For each unit the diff adds or changes, run every law's diagnostic against it. A
diagnostic with no clean answer is a candidate; name the law. This angle carries
the laws with no angle of their own: [LAW:decomposition],
[LAW:effects-at-boundaries], [LAW:no-shared-mutable-globals],
[LAW:domain-language], [LAW:comments-carry-meaning], [LAW:verifiable-goals],
[LAW:nothing-unseen]. A change with no test of its behavior, or whose work emits
no event, is unfinished.

### Cited but false

Grep the diff and every file it touches for `[LAW:`. For each citation, run that
law's diagnostic against the code under it, not against the comment - the
comment reads the same whether the code obeys the law or breaks it. Candidates:
code that does not do what the cited law requires (a `[LAW:one-source-of-truth]`
over a second copy); a token that is not in the index; an `exception:` whose
reason is convenience or "for now"; a citation used as a license, arguing in
prose that a guard stands at a real boundary [LAW:no-defensive-null-guards] - a
real boundary shows in the code as a parsing unit and the type it returns.

### Citation missing

The laws require a citation wherever a law shaped a decision. Walk the diff for
decisions that carry none: a new type or state; a check at a boundary; a null
check; a catch or a default; a flag or mode; a cache or copy; module-level state;
a dependency across modules. An uncited decision is a law applied in silence or
a law never consulted, and the second is usually a violation - run the
diagnostic and report which. A violation with no `exception:` marker is reported
as the violation, and says the marker is missing.

### Special cases

Check that each change fixes the root cause at the right depth rather than
patching a symptom with a fragile bandaid. Check these signs for actual cost in the changed work.

- a branch on a literal, a name, the caller, or the environment
  [LAW:dataflow-not-control-flow];
- an early return or a guard with no else [LAW:no-defensive-null-guards];
- a flag, a mode, or a parameter only one caller passes [LAW:no-mode-explosion];
- siblings that differ only in configuration [LAW:one-type-per-behavior];
- a check that hands back the type it was given [LAW:parse-dont-validate];
- `for now`, `temporary`, `workaround`, `TODO`, `until` - in code, comments, or
  commit messages [LAW:escape-local-minima].

For each, ask what discriminator or constraint the type is missing
[LAW:types-are-the-program], and name the more general change to the underlying
mechanism that makes the case disappear. Omit suggestions whose added machinery costs more than the problem.

### Edge cases

An edge case the code must handle is usually a state the design made possible.
For every edge the diff handles - empty, missing, None, duplicate, out of order,
retried - find the code that makes that state reachable, wherever it lives. If
the change creates or depends on a broken invariant, name the cause. Examples
include a function that returns None where
it should fail [LAW:no-silent-failure], a type that admits the illegal state
[LAW:types-are-the-program], a second copy that can disagree
[LAW:one-source-of-truth]. The handling in the diff is only the symptom. An edge
the domain itself has is not a finding.

### Reuse

Look for duplicated policy in the change [LAW:one-source-of-truth]. Identify
the existing owner and explain what would otherwise have to change twice.

### Simplification

Flag unnecessary complexity the diff adds: redundant or derivable state,
copy-paste with slight variation, deep nesting, dead code left behind, redundant
computation or repeated I/O. Name a simpler form that preserves behavior
[LAW:polishing-by-subtraction]. A longer fix can simplify ownership.

### Conventions (CLAUDE.md)

Find the CLAUDE.md files that govern the changed code: the user-level
~/.claude/CLAUDE.md, the repo-root CLAUDE.md, plus any CLAUDE.md or
CLAUDE.local.md in a directory that is an ancestor of a changed file. Read each
one that exists, then check the diff for clear violations of the rules they
state. Only flag a violation when you can quote the exact rule and the exact
line that breaks it, and name the CLAUDE.md path in the finding.

Law, cleanup, and conventions candidates use the same `file`/`line`/`summary`
shape; in `failure_scenario`, state the concrete cost instead of a crash: the
illegal state now representable, what is duplicated and will drift, what later
changes must work around, or which CLAUDE.md rule is broken.

## Phase 2 - Judge the evidence

Group duplicates by cause. Drop unsupported, unrelated and out-of-pass findings.
Rank by actual impact. Reserve major for substantial failures or, on passes 1–2,
a consequential design flaw that blocks sound delivery. Explain the consequence.
A reviewer's label alone never forces a fix or a rewrite.

## Output

Return a JSON array, most consequential first. Use `[]` when empty. Include only
the findings that meet this pass's rules. There is no quota.

```json
[
  {
    "file": "path/to/file.ext",
    "line": 123,
    "summary": "[LAW:<token>] one-sentence statement of the violation or bug",
    "failure_scenario": "concrete inputs/state -> wrong output/crash, or the concrete cost"
  }
]
```

Begin a law-based summary with the relevant law token. Mark a major finding
`MAJOR` in its summary. On pass 3+, report only concrete bugs. If there are no
majors, print `NO MAJOR FINDINGS` on its own line after the array, even if
there are minor bugs. This ends review of that work. Do not request another
pass or call ReportFindings.
