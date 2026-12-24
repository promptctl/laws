Each version's section is written in the PR that bumps `.claude-plugin/plugin.json` beside this file; `claude plugin tag plugins/laws --push` then publishes it as the release notes. Procedure: https://github.com/promptctl/.github/blob/master/RELEASING.md

## v0.54.0 - 2026-12-23

- laws(lit-workflows): the plugin's lit workflows load from the plugin itself. At session start the router's one SessionStart hook runs `lit workflows register` on `workflows/`, which adds that directory to the session's `LIT_WORKFLOW_PATH`, so lit reads `laws-plan-review` and `laws-law-review` from the installed plugin in exactly the sessions it is enabled in. Disabling or uninstalling the plugin takes them away, and an update is read at once. Without lit on `PATH` nothing is registered; a refused registration exits 2 with lit's reason on stderr. Needs a lit with `lit workflows register`. `/laws:install-lit-workflow` and its installer are removed, and the definitions moved from `skills/install-lit-workflow/definitions/` to `workflows/`. Copies an earlier install left in `workflows/laws/` under lit's config directory outrank the plugin's; delete that directory

## v0.53.0 - 2026-12-05

- laws(code): the S/M/L rungs are gone. `skills/code/references/rung-s.md` and `rung-m.md` are deleted, along with the rung markers in the law sources, the profile that gave each law a rung, and the proposed rung table. The generator writes `SKILL.md` and `agents/code.md` only, and their text is unchanged: the profile gave every law L. Session start no longer names the `rung-s.md` path, and no longer refuses to start when it is missing. A skill that read either file by path should load `laws:code` instead

## v0.52.0 - 2026-11-22

- laws(install-lit-workflow): new skill, `/laws:install-lit-workflow`, which installs the plugin's lit workflows when a person runs it. It replaces the SessionStart hook added in 0.51.0, which is removed along with its rule change: the router's one-injecting-hook-per-event wording and test are back to one hook per event. The skill copies the definitions where the hook linked them, so an update to the plugin cannot leave lit reading nothing, and lit says nothing about a link that points at nothing. Running it again brings the copies up to date and removes any the plugin no longer ships. Anyone who got the 0.51.0 links keeps them until they run the skill, which replaces each link with a copy
- laws(lit-workflows): the definitions moved from `lit-workflows/` to `skills/install-lit-workflow/definitions/`

## v0.51.0 - 2026-11-22

- laws(lit-workflows): new - the plugin ships lit workflow definitions in `lit-workflows/`, and a SessionStart hook links them into lit's global workflow layer (`workflows/laws/` under lit's config directory), where they reach every project lit tracks. `laws-plan-review` fires as a ticket leaves `plan` and tells the agent to run `/laws:plan-review` on it; `laws-law-review` fires as a ticket enters `review` and tells the agent to run `/laws:law-review` on its pull request. The links point at the plugin's own files and are redrawn at every session start, a definition the plugin stops shipping is unlinked, and an install that fails stops with the reason shown
- laws(router): the rule is one injecting hook per event. The installer is a second SessionStart command that injects nothing

## v0.50.1 - 2026-11-22

- laws(plan-review): the reviewer loads the `laws:code` skill as its first step, and the skill no longer forks the `laws:code` agent. The skill needs nothing from this plugin but that skill's name, so it can live in another plugin

## v0.50.0 - 2026-11-22

- laws(plan-review): rewritten around what a plan is under the laws - a strategy and the decisions that had to be settled before code, with the rest left to a builder who holds the same laws. The skill forks the `laws:code` agent, so the reviewer holds the laws as its system prompt, and it takes a ticket or a plan file. One reviewer lists everything the plan commits to - its beliefs about the present code, its decisions, its claims about the result, its checks for done - and tests each one: beliefs against the code, decisions as the design they produce (parts, seams, facts, time, world, done) under each law's diagnostic, claims by walking the built design forward. What the plan leaves open is not a finding. An omission is reported only where the work meets a problem the reviewer can show in the code, the plan has no answer to it, and getting past it takes design. Every wrong commitment is reported. The plan fails only for what a build cannot absorb - the strategy does not survive the correction, or a problem needs design the plan lacks - and the rest are listed for the builder to correct along the way, so a plan gets through in one review or two. The report also lists the beliefs it checked in the code and what it could not read. The finder angles, the JSON output, the review-iteration argument, the hand-offs to other skills and the `NO MAJOR FINDINGS` phrase are removed

## v0.49.0 - 2026-11-22

- laws(plan-review): new skill - a forked Opus review of an implementation plan against the laws, before any code is written. It loads `laws:code`, reads the ticket and the code the plan will land in, checks every claim the plan makes about that code, and judges each design decision: placement of state and checks, second mechanisms, special cases, reachable edge states, total complexity, and whether the steps deliver the ticket. It keeps `laws:law-review`'s review-iteration tailoring, flawed-premise escalation, root-decision hand-offs and `NO MAJOR FINDINGS` phrase, and returns findings anchored to plan steps
- laws(law-review): the review-iteration tailoring and flawed-premise escalation merged in #115 ship in this release

## v0.48.0 - 2026-11-18

- laws(audit): new skill - a forked Opus audit of a whole codebase. It splits the code into many overlapping areas, runs `laws:law-review` on each in parallel, dedups across the reviews, and ranks findings into root causes, the bugs attributed to them, and cleanup. In a project with a ticketing system it files one epic, one minimal ticket per root cause - whoever pulls it files the research-and-plan, fix, and test tickets - and one cleanup ticket; otherwise it returns the buckets as markdown lists

## v0.47.0 - 2026-11-18

- laws(law-review): new skill - a forked code review whose standard is the laws. It loads `laws:code` first, then judges the diff and the code the diff touches or works around. Beside the correctness, cleanup and CLAUDE.md angles it looks for citations the code does not live up to, decisions with no citation, special cases, and edge cases traced to the code that makes them reachable. Every finding is reported, with no maximum. Findings that trace to one decision are led by that decision, and its summary can name `skillz:lets-take-a-step-back` or `skillz:something-just-came-up`, which ship in the skillz plugin

## v0.46.0 - 2026-11-11

- laws(prompt): the skill runs with `context: fork`; its structure is unchanged. The craft adds a requirement to use standard software engineering terms, not invented words or phrases
- laws(router): the routing text is now plain: use `laws:code` to write code, `laws:prompt` to write a prompt, and no specific skill when neither applies

## v0.45.0 - 2026-11-10

- laws: the plugin keeps four skills: `laws:code`, `laws:testing`, `laws:prompt`, and `laws:observability`, renamed from `laws:code-observability`. Cut: `laws:intent`, `laws:chat`, `laws:ticket` (disabled), and with it the session-start intent pointer and the engagement text's pointer to laws:intent. Moved out: `laws:application-spec` (now `clean-room`) and `laws:spec` to the skillz plugin (promptctl/skillz); `laws:backlog` and `laws:backlog2` to the owner's personal skills. The roundtrip evals of the removed skills and the prose goals doc are deleted. A session holding a removed name finds no skill under it

## v0.44.0 - 2026-11-10

- laws(router): one hook per event. The `LAWS_PER_TURN_S` setting and the six `engage-s` hooks that carried it are removed; every message runs one hook again, and the router tests fail if an event gains a second

## v0.43.0 - 2026-11-09

- hooks(engage): the per-turn engagement text is rewritten. It now asks the agent to weigh the purpose of its actions as well as the laws - whether the task's specifics serve the goal it is aimed at - since diligent work toward the wrong goal is the worse failure. It names judgement as what keeps the agent autonomous and the laws as its source, and holds that the goal is built in every action. It still asks for the engagement to be written in the chat, and the laws:intent sentence is unchanged

## v0.42.0 - 2026-11-09

- laws(code): `laws:code` is also an agent, `agents/code.md`, generated from the skill's sources: its system prompt is the skill's body, its description is for delegating a forked code review, and its frontmatter sets a one-hour prompt cache, so reviews forked within the hour read the laws from cache. The craft guard counts code as engaged inside the agent, so `laws:prompt` is refused there. The skill itself is unchanged

## v0.41.2 - 2026-11-09

- laws(code): the token cap is removed - the recorded token counts, the generator's count check, and the profile's `model` and `budget` keys. A profile is its rung table; `generate.py --check` checks only that the outputs are current

## v0.41.1 - 2026-11-01

- laws(prose): `design-goals-prose.md` restored; v0.41.0 removed it with the skill

## v0.41.0 - 2026-11-01

- laws(prose): skill removed, with its goals doc and roundtrip eval. The router tests that used it as the example of a compatible craft use `laws:chat`

## v0.40.0 - 2026-10-31

- laws(intent): new skill - a requester's correction or constraint is read for the general rule it is an instance of, and the rule with its reason is what gets recorded, in plain technical language, never their words. Three steps to find the rule, two checks before it is written, intensity read as weight not scope, the current request outranking any extracted rule. Pointed at from the session-start text, the per-turn engage text, and the medium skills that fix the requester's intent before writing

## v0.39.0 - 2026-10-31

- laws(backlog): the description no longer says "Use when the deliverable is a slate of epics and issues", which matched filing any set of tickets, nor the "Do not apply to..." sentence after it. "Slate" becomes "collection" in the setup step, the craft, and the goals doc

## v0.38.0 - 2026-10-31

- laws(testing): `laws:code-testing` is renamed `laws:testing`; the content is unchanged

## v0.37.0 - 2026-10-31

- laws(code-testing): new skill, held beside laws:code - the layered test strategy guide, unchanged: suite speed as an architecture property, the four layers, the six design principles, test placement, suite mechanics, migration, metrics, anti-patterns, and a checklist (promptctl-unfiled-1eb2.zyl)

## v0.36.1 - 2026-10-26

- laws(prompt, prose, ticket, backlog, application-spec, spec, router): skills no longer tell the agent to carry the requester's requirements in the requester's own words or verbatim; they carry the requester's intent, complete, and a requester-imposed constraint stays marked as theirs without being quoted. Same change in the PRD template's source column, `working-with-skills.md`, and the craft guard's refusal message

## v0.36.0 - 2026-10-26

- laws(backlog2): new skill - tracker-agnostic standards for building and maintaining an engineering backlog: properties of a healthy backlog, item anatomy and per-type requirements, Definition of Ready, ordering, splitting, intake and triage, refinement, aging and retirement, health audit, and templates. Written from first principles, independent of laws:backlog (#96)

## v0.35.0 - 2026-10-03

- laws(code): SKILL.md is generated from per-law sources under `plugins/laws/source/code/` and is byte-identical to v0.34.0; two projections ship beside it, `references/rung-s.md` (each law's statement, diagnostic and lineage) and `references/rung-m.md` (S plus each temptation and its redirect) (promptctl-layers-4c0.1, promptctl-layers-4c0.2)
- laws(router): session-start names the path of `references/rung-s.md`, so an audit or review pass outside the plugin reads the S projection instead of the whole body (promptctl-layers-4c0.3)
- laws(router): `LAWS_PER_TURN_S=1` replaces the per-message engagement paragraph with the S projection, cut into parts under Claude Code's 10,000-character cap on each hook's context - 9,866 tokens per message against 216 off; default 0 (promptctl-layers-4c0.3)

## v0.34.0 - 2026-10-03

- laws(prose, spec, application-spec): each docs medium states domain language in its own words - write in the subject's vocabulary, reaching for its word before coining one; the project's own names alongside, spelled as the project spells them; a narrower corner adds its own terms; the layers combine and never replace one another. Paid for by cutting older text, mostly unmeasured frequency and causal claims, so each skill's token count goes down (prose craft -59, spec -56, application-spec craft -33) (promptctl-domain-language-ghn)

## v0.33.0 - 2026-10-01

- laws(code): add `[LAW:domain-language]` - name things in the language of their domain, the term another expert would recognize unprompted; the project's own names alongside, spelled as the project spells them; a subsystem may name more finely still; the layers stack and never replace one another. Cited from `[FRAMING:representation]`, `[LAW:decomposition]`, `[LAW:types-are-the-program]`, `[LAW:one-source-of-truth]`, `[LAW:comments-carry-meaning]`, and the recap (promptctl-domain-language-oq5)

## v0.32.0 - 2026-09-29

- laws(code): `[LAW:nothing-unseen]` gains two claims - observability is a property of the code's shape, not of the sink, and the instrumentation of a change is part of the change as its tests are; the RIGHT example emits the default field set; the closing pointer loads laws:code-observability on first contact with a codebase whose units of work emit nothing (promptctl-observability-8nr)
- laws(code-observability): the on-ramp - what a fully observable system has, the floor (wrapper, event type, fact call, OTLP export edge with JSONL file fallback and the `sink`/`sink_error` fields), the default field set, and the retrofit order reframed as how coverage grows per change; names no deployment (promptctl-observability-8nr)

## v0.31.0 - 2026-09-27

- laws(code): add `[LAW:nothing-unseen]` - the running system exposes its own state in all three conditions, working, broken, and unknown; one wide event per unit of work from the substrate every unit passes through, from the first commit; zero and absent are different facts; a telemetry failure is itself telemetry (promptctl-observability-gba)
- laws(code-observability): new skill, held beside laws:code, carrying `[LAW:nothing-unseen]`'s per-domain bindings - what the shared layer is for a service, a CLI, a job, a migration, a distributed hop - the retrofit procedure, and the constraints every binding must survive (promptctl-observability-gba)

## v0.30.0 - 2026-09-26

- laws: remove the hosted-session injector, the `claude-laws` launcher, `install-launcher`, `laws-switch`, and `laws-excise.js` - the in-session craft switch moved out of this repo (owner decision 2026-09-24; preserved on `keep/craft-switch`, see design-docs/craft-switch-preserved.md) (promptctl-injector-wih)
- laws(router): the compatibility refusal no longer offers a switch; it names a fresh session as the way to the other craft (promptctl-injector-wih)

## v0.29.0 - 2026-09-24

- laws(backlog): plan the whole arc at the detail you have - far work is a ticket that states what is unknown, and each unknown is its own ticket ranked ahead of the work it gates, never mixed with build work (#74)

## v0.28.0 - 2026-09-21

- laws(spec): add the spec medium - PRD, FSD, and Technical Spec templates tied by a traceability matrix (#67)
- laws: restore the laws skill's frontmatter, without which the skill did not register (#67)
- laws: describe craft incompatibility generically, so no comment names one craft against another (#67)
- laws(router): drop the dead conflict-clause renderer; the deny message carries the subagent brief (#67)

## v0.27.0 - 2026-09-21

- laws(code): add [LAW:escape-local-minima] - the cheap "doesn't make anything worse, until we have X" choice pauses the work and the escape becomes the work (#68)

## v0.26.0 - 2026-09-13

- laws(backlog): add the backlog medium - plan the work you know how to do, bricks, checkpoints (#54)
- laws(backlog): quote the skill description so its colon parses (#55)

## v0.25.0 - 2026-09-03

- laws(prompt): make the hold the spine of the craft - every text enters at distance zero (#41)
- laws(prompt): measure distance at fire time, and split every prompt along objective vs. constraint (#40)
- injector: host the extracted bundle under node, with a boot self-check and a stock fallback (#39)
- refactor(memento): replace the moved skills with pointers to their own repo (#38)
- horizon: seed a run's time zero, reproducibly, from the reference seed (#36)
- injector: recover the bundle in memory from the installed binary (#37)
- horizon: pin the controlled-inclusion instrument, recorded per run (#35)
- Declare markdown out of review scope, and drop paths-ignore (#30)
- memento(context-ceiling): enforce the ceiling where an autonomous session can see it (#34)
- feat(memento): lower the context ceiling to 250k, and give the number one home (#33)
- ci(review): reconverge code-review.yml; the workflow now excludes itself from review (#32)
- Make polishing-by-subtraction citable, and stop comment bloat in review responses (#29)
- ci(release): trigger on master after the default-branch rename
- memento(finalize): the escalation to KILL now asks who it is killing
- laws(inspect-eval): the frontier comment outlived the decision it described
- laws(launcher): release the port hold on every path that leaves, not just the good one
- laws(excise): the switch-gate comment described a design that was never built
- laws(router): a transcript that would not resolve now says so
- laws(launcher): one rule for handing a session back, and one arm per flag
- memento(finalize): a successor that never came up is torn down, not left racing
- laws(inspect-eval): a silent target is the fourth arm, and every call now carries a clock
- laws(excise): which crafts exist is derived, never enumerated
- memento(address-pr-reviews): a promised page nobody named is an error, not a stop
- memento(finalize): say which transport honours --reset, because two of three cannot
- laws(seams): the reload is done — the ledger said it was still to build
- memento(address-pr-reviews): one enforcer for response shape, and cover the paging
- memento(finalize): name the detached path's own failure arms
- memento(finalize): prove the process we retire is the one we captured
- laws(launcher): a switch that cannot be applied hands the session back, resumed
- laws(injector): a dropped socket rejects in-flight calls instead of hanging them
- laws(policy): the policy file is the one source for enforcement AND for the text
- memento(finalize): every session gets the same close-out capability - add the detached-window transport
- routing(gate): release the connect timeout so a completed switch is not stuck 15s
- routing(gate): stop counting discarded transcript branches as engaged crafts
- routing: prefer a fresh subagent over stacking crafts, and say why not a fork
- routing(gate): the craft conflict is directed, not a mutual incompatibility
- Paginate the review-thread read so a long-running PR stays fetchable
- routing(gate): retire the whole conflicting craft set, not one member of it
- routing(gate): stop pinning a session id the user already chose
- routing(gate): make an inspector refusal fail instead of reading as success
- Paginate the reviews read that finds blocking change requests
- routing(gate): identify the switch's owning session instead of inferring it (promptctl-routing-rat.5)
- routing(gate): offer the switch only where it can actually be enacted (promptctl-routing-rat.5)
- routing(gate): stop claiming an ordering the summary flow cannot deliver (promptctl-routing-rat.5)
- routing(gate): retire the craft's engagement, not just its guidance (promptctl-routing-rat.5)
- repo: untrack .in_use/44765 — Claude Code plugin bookkeeping, not source
- routing(gate): put the plugin bin dir on PATH so the deny's instruction is runnable (promptctl-routing-rat.5)
- routing(gate): the reload — claude-laws launcher, laws-switch, and the four-option enactment (promptctl-routing-rat.5)
- routing(gate): SEAM 1 retired — the hook payload already carries transcript_path (promptctl-routing-rat.5)
- routing(gate): the rewind is disk surgery — rewindTo(), verified live (promptctl-routing-rat.5)
- routing(gate): measured — disk-only rewind does not survive --resume on 2.1.226 (promptctl-routing-rat.5)
- routing(gate): injector foundation — inspector channel re-verified on CC 2.1.226 (promptctl-routing-rat.5)
- routing(gate): one source of truth for craft compatibility; correct the runtime gate to fire only on incompatible pairs (promptctl-routing-rat.5)
- memento(finalize): prove the pane we deliver into is really ours, and test it (#22)
- memento(context-ceiling): force the close-out at the 350k token ceiling (#21)
- fix(ci): pass CLAUDE_CODE_OAUTH_TOKEN so PROVIDER=auto can authenticate (#20)
- repo: ignore Claude Code's .in_use bookkeeping and Python bytecode
- memento(finalize): --reset states the next session's context instead of guessing it
- memento(address-pr-reviews): stop restating message-in-a-bottle's delivery semantics
- memento(finalize): delete the drop-file fallback — no transport is a failure, not a delivery
- skills(laws): the session that writes the artifact reads the craft itself (promptctl-routing-rat.3) (#19)
- evals: delete the single-session eval system (#18)
- hooks: compatibility-gate the craft guard - coexist by default, refuse only laws:code + laws:prompt (promptctl-routing-rat.2) (#17)
- memento(finalize-session): gate iTerm2 goal-carry on a readiness probe, not a fixed sleep (#16)
- plugins(memento): extract workflow tooling into its own plugin; symmetric plugins/{laws,memento} (#15)
- evals(suites): headroom for the code suite - a held-out-coverage task and its honestly-recorded campaign (#14)
- evals(suites): the laws:code suite — four tasks, one-command runs, a live sensitivity record (#13)

## v0.24.1 - 2026-08-01

- hooks: minimal route text - lean on skill descriptions, drop disabled laws:ticket route (#12)

## v0.24.0 - 2026-08-01

- hooks: guard one-craft-per-session - refuse a second medium load (promptctl-routing-rat.1) (#11)
- ticket(craft): draw destination-vs-mechanism on the boundary axis, so a precise output isn't stripped (#10)
- evals(judge): an optional reference-anchored judge tier, trusted only after human agreement (#9)
- evals(compare): repeated runs expose the harness's own noise floor (#8)
- evals(compare): one command that runs a task across arms and reports which did better (#7)
- evals(run): a single scored run joining one task and one configuration (#6)
- evals(configs): a configuration format that names a skill body by git ref, or none (#5)
- evals(tasks): a task-spec format pinning repo, commit, task text, and a machine criterion (#4)
- evals(isolation): prove Opus by reading the account banner, not by asking the model (#3)
- evals(driver): complete turns whose replies exceed the visible pane (#2)
- evals(driver): a tmux turn-driver that refuses to emit a bad turn (#1)
- chore(ci): install agent code-review action
- skills(prompt): green language, no reflexive absolutes, integrate-don't-append; one craft per session may be held directly
- skills(code): restore parse-dont-validate as a first-class law; make the boundary exception structural
- chore: track lit integration files, ignore local research scratch
- skills: add project-local laws skill governing laws-skill edits
- skills(prompt): recast far-end device craft as reveal-don't-fog
- skills: drop the "verifiable acceptance criterion" bullet from dispatch skills
- style: normalize em-dashes to hyphens across docs, skills, and scripts
- skills(ticket): replace frontmatter description with PLACEHOLDER
- evals(isolation): isolated interactive session that proves Opus + no CLAUDE.md leak
- skills(ticket): keep subagent-dispatch prompts clean of orchestrator solutioning
- skills(prompt): add proportion principle carried by the orchestra metaphor
- skills(ticket): distinguish requester-imposed constraints from agent-invented mechanism

## v0.23.0 - 2026-07-27

- skills: add laws:application-spec - clean-room spec of an existing application - bump 0.23.0

## v0.22.0 - 2026-07-26

- ci: release workflow - immutable tag, GitHub release, changelog on version bump
- docs: working-with-skills - orchestrator never reads a skill body
- docs: design-goals doc per skill (chat, code, prompt, prose, ticket)
- laws: ticket - from-scratch rewrite of the craft; 38KB→12KB, no cold-executor frame - bump 0.22.0
- skills: artifact crafts move behind references/craft.md dispatch bodies - bump 0.21.0
- skills: add laws:chat - replies to the user present in the session - bump 0.20.0
- laws: ticket - migration proof is a repo fact, not measuring apparatus - bump 0.19.1
- laws: ticket - spikes pay out in backlog structure; verifiability bends for no ticket type - bump 0.19.0
- laws: ticket sizing gains a floor - the boundary tax ends confetti tickets - bump 0.18.0
- skills: add laws:ticket - a plugin-owned 4th medium route - bump 0.17.0
- readme: lead with the payoff - code that holds up, not medium-scoped guidance
- prose: aim is simplicity, and goals decide what is load-bearing - bump 0.16.0
- laws: comments-carry-meaning keys on altitude, not duplication - bump 0.15.0
- laws: comments-carry-intent keys on duplication, not obviousness - bump 0.14.0
- hooks: comments explain why, not the absent jq - bump 0.13.1
- hooks: drop jq - pure-bash printf, pre-sanitized text - bump 0.13.0
- hooks: bmf's engagement text verbatim, one source of truth - bump 0.12.0
- hooks: name laws and devices explicitly in the reminder - bump 0.11.0
- hooks: engage ping is pure reinforcement, not re-routing - bump 0.10.0
- prompt: add [DEVICE:] citation protocol, parallel to [LAW:] - bump 0.9.0
- hooks: once-per-session engagement, not per-prompt routing - bump 0.8.0
- rename: guidance skill -> prompt (laws:prompt), bump 0.7.0
- guidance: drop the style-exemplar specimen - the shipped docs are the exemplars
- guidance: self-exemplifying rewrite - the document practices what it teaches
- guidance: cover the whole continuum - add the proximate end (task prompts)
- guidance: add regime section - same physics, four axes, terseness licensed by proximity
- rename: guidance-authoring skill -> guidance (laws:guidance), bump 0.2.0
- chore: MIT license + point repository at promptctl/laws
- fix(hooks): degrade to silent no-op when jq is missing
- fix(hooks): wrap events in top-level hooks object - required for registration
- feat: initial release of the laws plugin (laws@promptctl)

