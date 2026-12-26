# Principles

For a director who doesn't read code, with Claude as the builder. Each rule says why, then its
label (✅ tested, 🟡 sourced, 🔶 draft: see `README.md`), where it comes from, and when it was last
checked. "Claude Code docs" means Anthropic's own pages at code.claude.com/docs; "Matt Pocock,
video N" means the list in `SOURCES.md`.

## The code

1. **Claude copies the code it finds.** Tidy code gets tidy additions, messy code gets more mess. 🟡
   *Source: Claude Code docs, best practices: "Claude starts every task by reading your code" ("Tell
   Claude what it can't see"), and a rules file should name "an old pattern that's everywhere but
   that new code must not copy" ("Keep CLAUDE.md short"), checked 2026-12-22; Matt Pocock, videos 01
   and 07, last checked 2026-11-19. Not yet logged in a project of
   ours.*
2. **Few, deep pieces.** Group the code into a small number of parts, each doing a lot behind a
   small, clear front (its *interface*), with folders that match how the project thinks. Claude
   arrives with no memory every session; this is how it finds its way. ✅ tested in a real project (SIEGE)
   *Source: John Ousterhout, A Philosophy of Software Design; Matt Pocock, videos 01 and 02. Last
   checked 2026-11-19.*
3. **Tests at the fronts of those parts.** Test what a part does through its front, not its insides.
   A bug fix starts with a test that fails on that bug. If two fixes built on the same guess both
   fail, test the guess itself before a third; if it holds, the approach may be wrong, so say so.
   ✅ tested in a real project (SIEGE)
   *Source: Matt Pocock, `tdd` and `diagnosing-bugs` skills; Claude Code docs, "Best practices";
   Lauren Tan, pstack, `principle-attack-the-premise`; Jesse Vincent, superpowers,
   `systematic-debugging`. Last checked 2026-11-21.*
4. **One word for one thing.** Keep a word list (`docs/TERMS.md`) of the project's own words and
   their names in the code. Claude's replies get shorter and clearer, and the code's names match the
   talk. ✅ tested in a real project (SIEGE)
   *Source: Matt Pocock, videos 18 and 19; Eric Evans, Domain-Driven Design. Last checked 2026-11-19.*
5. **Write down the surprising decisions.** A short record (an ADR, in `docs/adr/`) for each choice
   that's hard to undo, surprising without context, and a real trade-off, so no one "fixes" it
   later. ✅ tested in a real project (SIEGE)
   *Source: Matt Pocock, video 18 and `domain-modeling` skill. Last checked 2026-11-19.*
6. **Reuse before you build.** A new feature starts by naming the existing systems it will use
   (from `docs/SYSTEMS.md`, the map of what exists and where), and says why it needs anything new.
   One home for each kind of thing: all gameplay numbers in one place, all asset paths in one place.
   🔶 for the map and the "reuses" line in every plan; ✅ tested in a real project (SIEGE) for the
   single homes (its `Tuning` and `GameAssets`, the second enforced by tests).
   *Source: a real project (SIEGE), its systems map and architecture tests;
   `FAILURE_MODES.md` §3. Last checked 2026-12-08.*
7. **Tidy what you touch; restructure on purpose.** Each task leaves the code it touched clean
   (clear names, no code its change made obsolete), checked where the work is reviewed. It doesn't
   tidy unrelated code: that's how untargeted changes happen. Bigger restructuring gets its own
   session, after a survey has said where the code is tangling, with behaviour unchanged and the
   tests and smoke check green throughout. 🔶
   *Source: Matt Pocock, video 02 ("How to de-slop a codebase ruined by AI");
   a real project's (SIEGE) SURVEY prompt; `FAILURE_MODES.md` §1 and §4. Last checked 2026-12-08.*

## The rules

8. **Keep `CLAUDE.md` short.** It's read every session, so it holds only what every session needs
   and Claude can't find in the code, plus pointers to the rest. Don't describe the file layout:
   Claude reads the repo itself. Add a line only when Claude makes the same mistake twice, or a
   review catches something it should have known. Rules for one folder go in `.claude/rules/` with
   a `paths:` filter; step-by-step procedures go in skills. Notes for people go in `<!-- -->`
   comments on their own lines, which Claude Code strips before Claude reads the file.
   ✅ tested in a real project (SIEGE) for a short file of pointers, with procedures in skills; 🟡 for
   the rest.
   *Source: Claude Code docs, "Best practices" ("Keep CLAUDE.md short", "What you can stop doing")
   and "How Claude remembers your project". Last checked 2026-12-08.*
9. **What a machine can check, a machine checks.** Safety rules and mechanical code rules become a
   hook or a test, not a sentence; written rules are for judgement calls. To decide which, ask: *if
   Claude gets this wrong once, can I take it back?* Wrong code can be reverted, so leave it to
   judgement; lost work or a leaked secret can't, so make it a hook. Making a line louder (IMPORTANT,
   capitals) doesn't help: current models follow plain wording, and emphasis makes them over-apply
   the rule. Keep the checks few, because each needs upkeep. ✅ tested in a real project (SIEGE),
   except the line on louder wording: 🟡
   *Source: Claude Code docs, "Best practices" ("Enforce the rules that can't have exceptions",
   "What you can stop doing"); Lydia Hallie (Anthropic), "Rethinking Claude Code Best Practices",
   12 Nov 2026; Anthropic, `skill-creator`; Birgitta Böckeler, "Harness engineering", 2 Apr 2026.
   Last checked 2026-12-08.*
10. **Never trust the model's memory** for facts about tools, libraries, engines or versions: give
    it the docs or have it look them up (for a niche engine like s&box, the engine's own docs server
    and skill, and the project's own working code). ✅ tested in a real project (SIEGE)
    *Source: Matt Pocock, video 13; a real project (SIEGE), see `SBOX.md`. Last checked 2026-12-08.*

## The work

11. **Agree before building.** Talk the idea through first: Claude asks, the person decides. Say
    *why* you want something, not only what. Facts are Claude's job to look up; decisions are the
    person's. Say how complete you want it: left alone, Claude builds the smallest thing that fits;
    "be ambitious: handle the edge cases and error states" changes that.
    ✅ tested in a real project (SIEGE) for talking it through, Claude looking up facts and the person
    deciding; 🟡 for saying why and how complete you want it.
    *Source: Claude Code docs, "Best practices" ("Write a specific prompt", "Brainstorm with Claude
    first"); Matt Pocock, videos 11, 12 and 25. Last checked 2026-12-08.*
12. **Say the target and the fence.** Every build prompt names what to change and what to leave
    alone. When the change is to something the game already has, it names that thing and says to
    change it (`FAILURE_MODES.md` §3). Changes the task really needs in shared code are fine when
    the plan or report says why; improvements nobody asked for are listed and asked about, not
    done; code that isn't otherwise changing isn't reformatted. At the end, every changed file is
    accounted for.
    ✅ tested in a real project (SIEGE) for naming what to leave alone; 🔶 for the changed-file check
    and for naming the existing thing.
    *Source: ArjanCodes, "7 Things AI Coding Agents Get Wrong", 6 Nov 2026;
    a real project's (SIEGE) spec reviewer (scope creep); `FAILURE_MODES.md` §1, and §3 for naming
    the existing thing (added 2026-12-22). Last checked 2026-12-08.*
13. **Size the job first.** Small: just do it. One session's worth: talk it through, then build. Too
    big and foggy: a plan of steps, worked one session at a time, riskiest unknown first.
    ✅ tested in a real project (SIEGE)
    *Source: Matt Pocock, videos 19 and 26; a real project's (SIEGE) `plan` skill. Last checked
    2026-11-21.*
14. **Prototype what can't be settled on paper.** Anything about look or feel gets a throwaway
    version you can try before it's built properly. A feel word can mean two things ("a snappier
    jump": a quicker take-off, or a faster fall?), so ask the one question that tells them apart. If
    words still can't settle it, the builder keeps the old version switchable by a dev command until
    the next play-test; the person tries both in the same spot, and the one not picked is deleted
    straight after. When the feel comes down to one number (a jump height, a turn speed), the person
    can set it themselves while playing, with one dev tune command, and the value they pick becomes
    the default. 🟡 for prototypes; 🔶 for the switch and the tune command (watch for: double work,
    so only when words can't settle it; switches and tune entries left behind; a tuned value lasts
    until the editor restarts).
    *Source: Matt Pocock, videos 10, 16 and 23 (checked 2026-11-19). The switch: an idea from outside
    review 1, a proposal written by Codex, so not a source, 2026-12-08. The
    tune command: an idea from outside review 3, built on s&box's console commands (s&box docs,
    `code/code-basics/console-variables`, checked 2026-12-10).*
15. **One job per fresh session.** The files and git history are the memory, not the conversation.
    `/clear` between tasks: a focused conversation gives better answers and costs less. The context
    window itself is rarely the limit any more. If you've corrected the same thing twice, clear and
    write one better prompt instead of a third correction. ✅ tested in a real project (SIEGE)
    *Source: Claude Code docs, "Best practices" ("Keep cost and context down", "Steer the session",
    "What you can stop doing"). Last checked 2026-12-08.*
16. **Proof, not promises.** Every finished piece comes with evidence (the checks run and what they
    showed), says what those checks didn't cover (that's what the person tries by hand), and says how
    easy it is to undo. ✅ tested in a real project (SIEGE)
    *Source: Claude Code docs, "Best practices" ("Give Claude a check to run": ask for evidence);
    Anthropic, "How the Claude Code team does code review", 15 Oct 2026. Last checked 2026-12-08.*
17. **A fresh reviewer,** asking two separate questions: does it do what was asked
    (and only that), and does it follow our standards? Real problems only: a reviewer told to find
    problems always finds something, and fixing every finding adds clutter. Each finding points to a
    file and line and is checked before anything is fixed; style-only findings are dropped; old bugs
    go to the backlog; at most one re-review. Small changes skip the review, except in hard-to-undo
    areas (saved data, network messages, generated files; `REVIEW.md` lists more, 🔶). ✅ tested in
    a real project (SIEGE). Which changes get this review, which get more and which get the
    automatic checks only is in `REVIEW.md` (🔶).
    *Source: Claude Code docs, "Best practices" ("Review against your spec": "skip style"); Anthropic,
    "How the Claude Code team does code review", 15 Oct 2026; Matt Pocock, `code-review` skill.
    Last checked 2026-12-08. "At most one re-review" and "small changes skip the review" are the
    playbook's own choices, not these three sources' (Anthropic's post steps back after three
    rounds). The hard-to-undo exception follows Addy Osmani, `doubt-driven-development`
    (agent-skills, read 2026-12-21).*
18. **The person works at the two ends.** At the start: the idea, the decisions, the feel. At the
    end: trying it and saying what's wrong. The middle runs on rails.
    ✅ tested in a real project (SIEGE)
    *Source: Matt Pocock, videos 12 and 19. Last checked 2026-11-19.*
19. **Look back regularly.** Every few milestones, a retro reads the recent sessions and fixes the
    set-up: when a problem comes back, change the set-up so it's less likely next time. By hand, not
    automated. 🟡 (a real project's (SIEGE) first retro ran on 26 December 2026; v0.67
    holds what it taught)
    *Source: Matt Pocock, `retro` skill; Birgitta Böckeler, "Harness engineering". Last checked
    2026-11-20.*
20. **Save as you go.** Any long job writes its results to files step by step, so a cut-off (usage
    limits, a closed window) loses nothing. ✅ tested in a real project (SIEGE)
    *Source: a real project (SIEGE), 2026-11-14 (`LESSONS.md`). Last checked 2026-11-19.*
21. **Push back on limits.** Claude says plainly when an idea hits a technical limit or costs a lot,
    with numbers, and suggests what would work. The person decides, knowing the trade-off.
    ✅ tested in a real project (SIEGE)
    *Source: a real project (SIEGE), a rule its owner set on 2026-12-04. Last checked 2026-12-08.*

## Today's tools (recheck often)

22. **Effort is the thinking dial.** Use `/effort` (Claude Code) or the Effort menu (the Claude app),
    not "think hard" in the prompt. For one hard question in otherwise routine work, `ultrathink` in
    that one prompt. 🟡
    *Source: Claude Code docs, "Best practices" ("Change the model and effort", "What you can stop
    doing"). Last checked 2026-12-08.*
23. **Drop old workarounds.** No ALL-CAPS rules, no "keep going, don't be lazy", no subagents just to
    save context, no file-layout tours in `CLAUDE.md`: the current models don't need them, and some
    backfire. Give Claude a check to pass instead. 🟡
    *Source: Claude Code docs, "Best practices", "What you can stop doing". Last checked 2026-12-08.*
24. **Look at the platform maker's own code first.** Before planning a system most games on the
    platform have (movement, weapons and hits, networking, bots, UI), read how the engine's own
    components and the maker's public games do it, check it against the installed version, and say
    in the plan what you borrow and why you leave the rest. A reference, not a rule.
    ✅ tested in a real project (SIEGE)
    *Source: a real project (SIEGE), its owner's notes of 2026-11-21. Last checked 2026-11-21.*
