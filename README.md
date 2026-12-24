# laws

Claude Code writes code that runs. This plugin makes it write code that holds up.

At its center is a body of architectural judgment under one thesis: **design the
constraints so illegal states can't be represented, and the code nearly falls out for
free.** The types and constraints do the heavy lifting; the implementation is typically
mechanical and straightforward. When software is properly designed, the implementation
cannot be wrong by construction.

This isn't "write clean code" - it's something you can act on. When a function body
wants to branch, the type is missing a discriminator. When it wants a null guard,
some upstream signature is lying. When an error gets swallowed, a fire is burning
with the smoke alarm unplugged. The laws name each of these moments, quote the
rationalization you'll reach for, and tell you what to do instead.

Turned on, they change the character of the code Claude produces: fewer defensive
guards, no bags of optionals impersonating a type, no flags that never get deleted,
no `2>/dev/null` hiding the one failure that mattered. And every decision the laws
touch gets marked in the code itself - `// [LAW:no-silent-failure] reason` - so the
architectural reasoning is greppable in your repo and legible in review.

## What's inside

**The universal architectural laws** (`laws:code`) - the reason to install this.
Two root framings (a program is parts joined at seams; every representation is a map
that must match its territory) unfold into the rest. Each law carries a
statement, a metaphor built to travel to situations nobody foresaw, the exact
rationalization it has to defeat, a one-line diagnostic, and worked WRONG/RIGHT code.
Domain bindings sharpen them for UI, APIs, schemas, pipelines, distributed systems,
and CLIs. If you install nothing else here, install this.

**The craft of writing for LLMs** (`laws:prompt`) - a field manual for any text
another model will consume, from a throwaway subagent prompt to a CLAUDE.md that has
to steer sessions for months. Those two ends want opposite styles, and getting them
backwards is an expensive, documented failure. Six devices, their mechanisms, their
anti-goals, and a shipping checklist - written in the style it teaches.

**Testing** (`laws:testing`) - test strategy as an architecture property: four layers
(unit, integration, contract, end-to-end smoke), what each may touch, and the design
principles that keep most behavior testable in process, so the suite stays fast and
trustworthy as the code grows. Held beside `laws:code`.

**Observability** (`laws:observability`) - the domain bindings for
`[LAW:nothing-unseen]`: what a running system must emit so it can be understood from
its outputs, the smallest shape that satisfies the law before any backend exists, and
how coverage grows across a codebase that emits nothing yet. Held beside `laws:code`.

**The law review** (`laws:law-review`) checks the change and its effects against
`laws:code`. Fix concrete bugs in scope even if the fix adds code. On passes 1–2, weigh other improvements against their cost. From pass 3, bug fixes only. `NO MAJOR FINDINGS` or no accepted majors ends review of this work, even after edits or handoff. Otherwise re-review only substantial fixes to accepted majors that need independent verification.

**The plan review** (`laws:plan-review`) - a review of an implementation plan against
the laws, before the code exists. A plan settles a strategy and leaves the rest to
whoever builds it, so the review checks what the plan commits to and does not ask it
to say more. One reviewer that holds the laws reads the code the plan will land in and
tests every commitment: what the plan believes about that code, what it decides, what
it says will follow, and how it checks for done. Something the plan leaves out is a
finding only where the work meets a problem the plan cannot get past. Every wrong
commitment is reported, tied to the plan's words, a law, and the code. The plan fails
only when its strategy does not survive what was found, or a problem needs design it
lacks. The rest are corrections for the builder to make along the way, so a plan gets
through in one review or two.

**The audit** (`laws:audit`) - the law review across a whole codebase. It splits the
code into many overlapping areas, reviews them all in parallel, and ranks what they
find by root cause: the biggest, most architectural causes first, every other bug
attributed to one, cleanup last. It files a ticket per root cause and one for cleanup,
or lists them when the project has no ticketing system. The agent that pulls a root
cause ticket plans the fix and files its fix and test tickets.

A **router hook** loads the one matching skill at session start and re-engages it on
every message, because guidance only works if it's loaded when the work begins.

The two reviews of a ticket's work are asked for by the ticket tracker, in projects that
use [lit](https://github.com/promptctl/links-issue-tracker). The plugin ships two lit
workflows and registers them with lit at session start, so they reach every project lit
tracks while the plugin is enabled: lit asks for the plan review as a ticket leaves
planning, and for the law review as a ticket enters review.

## Why four bodies of guidance instead of one

Because an agent handed the laws applies them everywhere - and that is the bug this
structure exists to fix.

The laws are an aesthetic for code: subtract, deduplicate, one source of truth. Aim
that aesthetic at an LLM prompt and it guts it, because guidance lives on redundancy
and vivid repetition - precisely what the code laws tell you to cut. So each body of
guidance is scoped to its medium, and the router loads only the one that fits the work
in front of you. The split isn't
the point of the plugin. It's what keeps the point from eating itself.

## Install

```
/plugin marketplace add promptctl/laws
/plugin install laws@promptctl
```

That gives you the skills and the hooks. The hooks are pure bash - no dependencies,
nothing to configure. Nothing else is required.

With lit installed, lit asks for the reviews with nothing more to do: at session start
the hook runs `lit workflows register` on the plugin's `workflows/` directory, and lit
reads the two definitions from there for the rest of the session. This needs a lit with
`lit workflows register`. A project or global lit workflow with the same id,
`laws-plan-review` or `laws-law-review`, overrides or switches one off.

## Looking for clean-room, spec or backlog?

`clean-room` (formerly `application-spec`) and `spec` moved to the skillz plugin:

```
/plugin marketplace add promptctl/skillz
/plugin install skillz@promptctl-skillz
```

`backlog`, `backlog2`, `chat`, `intent` and `ticket` are no longer published.

## Looking for memento?

The `next`, `message-in-a-bottle` and `address-pr-reviews` skills used to ship from
this repo. They live in their own marketplace now:

```
/plugin marketplace add promptctl/memento
/plugin install memento@memento
```

That marketplace also carries `auto-bottle@memento` - the same close-out skill plus a
`Stop` hook that refuses to end a turn past a hard context ceiling until the close-out
has run.

## Why the skills read the way they do

Open `laws:code` or `laws:prompt` expecting a tight spec and you'll find something
long, repetitive, and heavy with metaphor - and you'll want to clean it up. Don't.

An earlier version *was* cleaned up: deduplicated, taxonomized, tightened into an
elegant derivation tree. It became a better specification and a measurably worse
prompt. Stripping the redundancy and imagery stripped exactly what made the guidance
fire at the moment of decision, hours deep in a session. The repetition is
load-bearing. `laws:prompt` documents the whole failure and the craft that replaced
it - read it before editing any skill body here.

## Uninstall

```
/plugin uninstall laws@promptctl
```

The hooks write only under your temp directory, and only for the session at hand - the
lock directories that record which crafts are engaged. Nothing of theirs persists.

The lit workflows go with the plugin. If an earlier version's `/laws:install-lit-workflow`
copied them into `~/.config/links-issue-tracker/workflows/laws` (under `$XDG_CONFIG_HOME`
when that is set), those copies persist and outrank the plugin's: delete that directory.
