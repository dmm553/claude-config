## Skills

If a row in the routing table below, or in a project CLAUDE.md's table, matches the request, load that skill before you start the work. For a handoff that lists steps, load each step's skills when you reach that step. If the skill will not load here, say so in one line and go on without it. Why: the skills carry the spec, build, and demo cycle and my review gates, and they load only when called.

@~/.claude/PRINCIPLES.md

## Global Skills Routing

| Topic | Skill |
|-------|-------|
| Git commits, pushing, branching, drafting commit messages | `git-commit` |
| Preparing a branch for a pull request (rebase, fold to one commit per feature, review until clean), opening a pull request, writing a PR body or description, `gh pr create` | `pr-create-task` |
| Quick code review, review changes, review diffs | `quick-review` |
| TDD, test-driven development, code, fix, implement, continue implementing, closing a bead once the work is done | `tdd-cycle` |
| Starting the run that builds a slice whose cards already exist, running work unattended, or "keep going until it's done" | `session-loop` |
| Writing, changing, or deleting code in any language; code comments, docstrings, doc-comments; any change to what a person sees or reads on an app's screens, including labels, help, and tooltip text, even where that text sits in a design document | `writing-code` |
| Making a page work on both a phone and a desktop; CSS breakpoints, fluid type, viewport units, media or container queries, mobile layout | `responsive-design` |
| Writing or restructuring prose a person reads — an email, a README, a report, a memo, a PR body, a runbook; organizing a brain dump, choosing section order, headings, or titles; prose that reads as AI-written; a PR review comment or reply, and anything else posted or sent in my name | `writing-prose` |
| Building a dashboard, a data report, or an analysis write-up; laying out a page of charts a reader has to make sense of; building or editing a status or health page | `dashboard-task` |
| An interactive, zoomable, or clickable map of a system's architecture; an explainer of how environments, deploys, and permissions fit together | `system-map` |
| Writing a spec or a design document, defining acceptance criteria, turning a design or discussion into requirements, deciding or sizing the next slice | `spec-task` |
| Creating the cards or tickets for a slice that is already specced, verifying a bd batch | `backlog-task` |
| Demoing a finished slice, showing what was built, taking feedback on it, closing out an iteration; sculpting or prototyping a new screen | `demo-task` |
| After a pull request review or the whole-branch review before a pull request found something: the retro of that run, and what its transcripts show about why our own reviews let it through | `retro-task` |
| Finding gaps in a design doc set, design holes, "what's missing from this design" | `design-gap-task` |
| Designing anything a person will see: a screen, a page, a layout, a visual style, a deck, a document's look; choosing style for an audience; giving an AI taste from ratings | `audience-taste` |
| Creating, updating, merging, or retiring a skill; capturing a repeated workflow; what should change about a skill or a CLAUDE.md | `systematize` |
| Handing work to a subagent, delegating, forking, spawning an agent or a workflow | `subagents` |

A machine may add rows through `CLAUDE-private.md`.

Work test-first; `tdd-cycle` names the two exceptions: `demo-task`'s rapid mode and a change that alters only what a screen shows.

When you edit a test, run the files you edited before you call the work done.
This holds for every kind of test, including a kind you were told not to run
in general.

@~/.claude/CLAUDE-environment.md
@~/.claude/CLAUDE-private.md
Read and write the Work vault only as the `work-vault` skill says, in a clone of its GitHub repository; never edit `~/obsidian/work`, because Obsidian Git commits that folder on its own.
