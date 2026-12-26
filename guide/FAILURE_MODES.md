# What goes wrong, and the fixes

AI coding goes wrong in predictable ways. The fixes work in **layers**: what the prompt says, what
the rules say, what a machine checks, and a routine that catches what slips through. A check a
machine runs beats a sentence Claude might skip (`PRINCIPLES.md` 9). Claude: read this before you
plan any building, and build the relevant fixes into every prompt.

| # | Failure | The fixes that matter most | Where in `starter/` |
|---|---|---|---|
| 1 | Changes something that wasn't the target | Target and fence in the prompt; plan lists the files; changed-file check; scope reviewer | `PROMPTS.md`, `CLAUDE.md` (done means), `review` skill |
| 2 | Breaks something while fixing something else | Run applicable tests against the actual change, and no test is weakened to get a pass (the report names any that changed); a smoke check of the core loop every milestone, fix or refactor; failing test first for every bug; fix every regression introduced here; the extra check that fits the change; what else uses shared code; tags | `.claude/hooks/`, `docs/TESTING.md` §5 and §5c, `docs/CODING_STANDARDS.md` §3, `bug`, `plan` and `review` skills, `UnitTests/` |
| 3 | New features ignore the game's existing systems | Systems map (kept honest by a test); "reuses" section in every plan; prompts that name the existing thing; one home per kind of thing; duplicate check in review | `docs/SYSTEMS.md`, `ArchitectureTests.cs`, `plan` skill, `review` skill |
| 4 | Code turns to spaghetti over time | Few deep modules; tidy what you touch; file-size ratchet test; engine-free areas test; rules in fixed steps; one state instead of flag soup; no fixing by waits; survey then tidy sessions; retros | `ArchitectureTests.cs`, `docs/CODING_STANDARDS.md` §1.3, §2 and §5, `bug` and `plan` skills, `PROMPTS.md` (SURVEY, TIDY) |
| 5 | Unity habits in s&box code | Check against the installed API reference, the API pages and optional docs search; copy a use from our own code; Unity-names test | `SBOX.md`, `ArchitectureTests.cs`, `CLAUDE.md` |
| 6 | Says "done" when it isn't | Proof in every report; desk checks commits and review | `CLAUDE.md` (report), `WORKFLOW.md` §7 |
| 7 | Work lost to a cut-off | Save as you go; wrap up at 85 to 90%; no long jobs in plan mode | `PROMPTS.md` (WRAP) |
| 8 | Over-building | Smallest thing that fits; reviewers report real problems only | `review` skill |
| 9 | Stale facts about tools | Look it up; pin tool versions; dated rules | `.mcp.example.json`, every guide file |
| 10 | Going in circles | Two corrections, then `/clear` and a better prompt; two failed fixes, then test the guess; what didn't work is written down | `bug` and `handoff` skills, `PROMPTS.md` (WRAP), `WORKFLOW.md` §6 |

---

## 1. Changing something that wasn't the target

**Looks like:** you asked for a new door and the movement code changed too; a "small fix" touched
eight files; names or formatting changed across files nobody asked about.

**Why:** the model sees something it thinks could be better and "helps", or it takes a shortcut
through code it doesn't understand. Each change is small; together they break things and make the
history hard to follow.

**Fixes:**
- **Target and fence in every build prompt** ✅ tested in a real project (SIEGE): what to change, what
  to leave alone, and "if something outside this seems to need changing, list it in your report and
  ask; don't change it." (ArjanCodes, 6 Nov 2026; `PRINCIPLES.md` 12.)
- **A plan before multi-file work lists the files it will touch** (the `plan` skill; "plan first if
  it touches several files" in the normal start prompt) ✅ tested in a real project (SIEGE) for planning
  first; 🔶 for listing the files.
- **The changed-file check** 🔶: before the commit, the builder lists every changed file against the
  plan. Record pre-existing edits first. Preserve them and pause on anything unexplained.
- **The spec reviewer asks "what was built that wasn't asked for?"**
  ✅ tested in a real project (SIEGE), in its review skill (scope creep).
- **The desk owns its files.** SIEGE used a hook for common edit attempts ✅. The starter
  can't rule out all changes. Compare the accepted base before FOLD ([Workflow §5](WORKFLOW.md)).
- **Generated files are changed through their generator,** never by hand
  ✅ tested in a real project (SIEGE).
- **Changes the task needs are fine; extras aren't** 🔶: shared code the feature really depends on
  can change if the plan or report says why. What's off limits is improving things nobody asked for,
  and reformatting or renaming code that isn't otherwise changing (a common AI habit that buries the
  real change in noise).
- **Tidy what you touch, restructure on purpose** (principle 7) 🔶, so feature sessions have no reason
  to tidy elsewhere.
- **Small commits** ✅ tested in a real project (SIEGE): one finished step per commit makes any stray
  change easy to see and undo.

## 2. Breaking something while fixing something else

**Looks like:** the lift works now, but the door doesn't; a fix in one menu breaks another; an old
bug comes back.

**Why:** the model can't see everything that depends on the code it changes, and without checks
nothing tells it.

**Fixes:**
- **Unit tests at the fronts of the game's parts, run before every code commit**
  ✅ tested in a real project (SIEGE). The revised starter hook checks specific commits.
  Confirm it loaded, the tested files match and a fresh result includes the expected tests 🔶.
- **Every bug fix starts with a check that fails on that bug,** then the fix, and the check stays as
  a regression test (the `bug` skill) ✅ tested in a real project (SIEGE).
- **Every new test is seen failing before the code that passes it** 🟡 ("red before green"): a test
  that has never failed may not test anything, for example one that sets a result itself instead of
  going through the game's front (Matt Pocock, `tdd` skill, "Rules of the loop", checked 2026-12-10;
  raised by outside review 3; starter `docs/CODING_STANDARDS.md` §3).
- **The extra check that fits the change** 🔶: the starter's `docs/TESTING.md` §5c pairs each kind of
  change (a rule, what's on screen, input, networking, saves, shared code, performance, uploads) with
  the check that could still show it's wrong. An idea from outside review 3.
- **Look where a code search stops** 🔶: when a plan changes shared code, it names what else uses it,
  including what a search misses (scenes and prefabs, saved data, network messages), and the check
  that shows they still work (Lauren Tan, pstack, `blast-radius` skill, read 2026-12-10; the `plan`
  skill).
- **The same event twice, and rules nobody can see** 🔶: the spec reviewer checks that a repeated
  event (a double click, a repeated message) counts once, and that a rule which changes what the
  player should do shows on screen. From a community skill on gameplay rules (abagames,
  `implementing-gameplay-invariants`, read 2026-12-10), whose author reports the second behind four
  of nine fixed bugs in one project (the `review` skill).
- **No test is weakened to get a pass** 🟡: the builder never changes what an existing test expects,
  loosens it, skips it or deletes it to make code pass. If a test looks wrong, it says so in its
  report, and the spec reviewer looks for changed expectations. A passing run can hide
  weaker coverage. Compare changed tests with the original requirement.
  (Anthropic, "Prompting best practices", sections "Avoid focusing on passing tests and hardcoding"
  and "Workflows across multiple context windows", checked 2026-12-08; `starter/docs/CODING_STANDARDS.md`
  §3, the `review` and `bug` skills.)
- **The report names every changed or removed test** 🔶 (added 2026-12-22, untried): a small change
  may get no review. So the builder's report names each existing test it loosened, skipped, removed
  or gave a new expected result, with what allows that, or says no existing test was changed. It's
  in the starter's changed-file check, and the desk looks for it when it checks a report
  (`WORKFLOW.md` §7). Watch for: a report that says no test was changed when the commit shows
  otherwise. (Source: under "The prompt names the existing thing" in §3. Last checked 2026-12-22.)
- **Search all callers.** Fix the current regression everywhere this work introduced it.
  Record independent older bugs with evidence in the backlog. If one prevents the current
  fix or puts saved work at risk, pause for a separate scope decision ([Review](REVIEW.md)).
- **Architecture tests guard the rules that hold the design together** (for example "asset paths
  live in one file"). Report inactive checks and verify the relevant cases separately.
  ✅ tested in a real project (SIEGE)
- **Play-test through the editor after each milestone,** with a dev command for anything new
  ✅ tested in a real project (SIEGE).
- **A smoke check of the core loop** 🔶: unit tests reach pure rules and
  some component behaviour (`SBOX.md` §4), but not real input, networking or the running
  game, so the gap is real. `docs/TESTING.md` §5 holds a short, fixed list of dev commands and the
  log lines each should produce (start a match, move, attack, win). The builder runs it at the end
  of every milestone, fix or refactor (the definition of done) and adds a line for each new feature,
  so a break in something old shows up the same day. A break found in play that no unit test can
  reach gets a line too (added 2026-12-22 from the playbook's own check of its gaps, 2026-12-20;
  untried; watch for the run growing past a few minutes).
- **Two failed fixes on the same guess: stop and test the guess** ✅ tested in a real project (SIEGE).
  A third fix on a wrong guess breaks more things.
- **Tags identify candidate versions.** Look up the human check in `PROGRESS.md` and
  [rehearse recovery](GIT_AND_GITHUB.md#safety) before relying on a save point.

## 3. New features don't use the game's existing systems

**Looks like:** a second health system next to the first; a new damage calculation instead of the
existing one; numbers hard-coded in a new file when every other number lives in one settings file;
two names for the same thing; asked to change one part of something, it builds a second copy of the
whole thing.

**Why:** each session starts with no memory. If finding the existing system is harder than writing
a new one, the model writes a new one.

**Fixes:**
- **A systems map, `docs/SYSTEMS.md`** 🔶 (✅ tested in a real project (SIEGE) as its
  `docs/ARCHITECTURE.md`): each system, what it owns, its front door (the class or function to call), and
  where it lives. The builder reads it before touching a system it hasn't read, and updates it when a
  system is added or changes shape (in the definition of done). **Kept short on purpose:** Claude reads
  code layout for itself, so the map holds only what the code doesn't say plainly (who owns what, the one
  front door, the one home for each kind of thing) 🟡 (Claude Code docs, best practices, "Tell Claude what
  it can't see", checked 2026-12-08). A stale map misleads, so **an architecture test fails when a folder
  under `Code/` isn't named in the map** ✅ tested in a real project (SIEGE, 2026-12-23: it caught a folder
  that had been missing since it was built): a new system can't arrive without its entry. **It also fails
  when the map names a first-level `Code/<Folder>` that doesn't exist** 🔶 (added 2026-12-22, untried;
  source under "The prompt names the existing thing" below). Neither half counts an empty folder, because
  git keeps none. The second half doesn't check deeper folders, files, a name with a dot unless a slash
  follows it, or a path with something before `Code/`. Watch for: a row written before its folder holds a
  file fails at the next code or scene commit; an edit to the map alone isn't checked until then; a note
  about the past that names an old folder fails too.
- **Every plan has a "Reuses" section** 🔶: which existing systems the feature builds on, and why
  anything new is needed. The spec reviewer checks it.
- **The prompt names the existing thing** 🔶 (added 2026-12-22, untried): when the change is to
  something the game already has, the build prompt, or the build-plan line it starts
  (`GAME_DESIGN.md` §0), names that thing by its `docs/TERMS.md` word and says to change it. For
  example: "give the existing <thing> one more <part>", not "add a <thing> with <N> <parts>".
  Watch for: second copies that still appear when the prompt did name the thing.
  (Source for this and the other drafts of 2026-12-22: the owner, 2026-12-20, named duplicate
  systems, fixes that break other things and the code map among four problems the playbook should
  cover, from seeing other people's projects; no case of our own is logged. Last checked 2026-12-22.)
- **One source for each gameplay value.** SIEGE used a single tuning class and a shared
  assets class ✅. The revised starter allows feature settings as well as shared defaults.
  Check which asset and colour rules are active in your game. A skipped rule proves nothing.
- **Many of one kind: decide where they live** 🔶: items, abilities or levels go in one code table or one
  s&box custom asset each, chosen in a decision record, and code never branches on a thing's name
  (starter `CODING_STANDARDS.md` §1.2; an idea from outside review 3).
- **One word for one thing** (`docs/TERMS.md`) ✅ tested in a real project (SIEGE): when the feature,
  the system and the code use the same word, the model finds the existing code by searching for it.
- **Search before you write** 🟡: before adding a class or helper, search the code for the word and
  its synonyms from `TERMS.md`. **And before you change** 🔶 (added 2026-12-22, untried; source
  under "The prompt names the existing thing" above): do the same before changing something the
  game already has. Watch for: a second copy built because the search missed the first under
  another name; long searches before a small change. Both are in the starter's `CLAUDE.md`.
- **The standards reviewer flags duplicated code** (the code-smell list)
  ✅ tested in a real project (SIEGE).
- **The review and the survey look for second copies in the code, not only the map** 🔶 (added
  2026-12-22, untried): the spec reviewer searches the code for what was built, and the survey looks
  for new code that copies an older system, and for one rule worked out in two places that must
  agree. A reason for building something new counts in the plan or in the report. Watch for: two
  things that look alike but do different jobs; a review that spends long on searching; a reason
  written only to get past the review. *Source: the playbook's own check of its gaps, 2026-12-20;
  for the rule in two places, Matt Pocock, video 02 (6:37); for the reason, the owner, 2026-12-22. Last
  checked 2026-12-22.*
- **Look at the engine maker's code first** for common systems (`PRINCIPLES.md` 24)
  ✅ tested in a real project (SIEGE).
- **Worth trying: a code intelligence plugin for C#** 🔶. Claude Code's docs say such a plugin lets
  Claude jump straight to a definition in a typed language instead of reading many files (best
  practices, "Connect the tools Claude needs", checked 2026-12-08). For C# that's Anthropic's
  `csharp-lsp` plugin, which needs the `csharp-ls` .NET tool installed ("Code intelligence plugins",
  checked 2026-12-08). It finds code, not the scenes that use a component (the `sbox-library`
  skill's topic `scene-components`). Its errors aren't s&box's: the whitelist check runs only in the
  editor's compile (error `SB500` in the engine at 26.12.08a, checked 2026-12-10), so
  `compile_status` decides. Untested with s&box projects; watch whether it holds files open while
  the editor recompiles.

## 4. Spaghetti code over time

**Looks like:** files that keep growing; one idea spread over many small files; classes that only
pass calls on; every change touches five places; the model starts getting confused in its own code.

**Why:** each session adds the quickest thing that works. Nobody steps back, and messy code teaches
the model to write more mess (principle 1).

**Fixes:**
- **Few, deep modules from day one** (principle 2), with folders per area.
  ✅ tested in a real project (SIEGE) for the modules and folders; 🔶 for starting on day one.
- **The file-size ratchet** ✅ tested in a real project (SIEGE): an architecture test fails when a code
  file passes 500 lines. Files already over get an allowance that may only shrink. Splitting by topic
  is the fix.
- **Tidy what you touch** 🔶: each task leaves the code it touched clean, and the review checks it
  on the work it reviews (principle 7; a small change may get no review: the starter's `CLAUDE.md`,
  definition of done, step 3). This stops most mess at the source.
- **Survey, then tidy** 🔶: at checkpoints (after a big system, before a new phase), a read-only
  survey lists where the code is tangling, most valuable first (a real project's (SIEGE) SURVEY
  prompt 🟡). Then a tidy session does only the items the person approved: behaviour unchanged, unit
  tests and the smoke check green before and after, no new features. A test added first records what
  the game does today, so where that looks wrong the session writes no test for it and reports it
  (added 2026-12-22, untried; AI-written tests can lock a bug in: Charoosaei, Richter and Papadakis,
  arXiv 2610.11835, a preprint on three projects, read 2026-12-20; watch for the odd behaviour
  changing in the tidy, with no test to notice). **Watch the cost:** on a Pro
  plan a tidy session takes allowance from features, so tidy at checkpoints only, a few items at a
  time.
- **Retros fix the set-up** 🟡: when the same mess keeps coming back, add a check or a rule.
- **The standards reviewer's smell list** ✅ tested in a real project (SIEGE): mysterious names,
  duplication, feature envy, shotgun surgery and the rest (`CODING_STANDARDS.md` §5).
- **Delete what a change makes obsolete** 🔶 (from pstack, `principle-subtract-before-you-add`;
  parked in a real project's (SIEGE) retro notes).
- **One state instead of flag soup** 🟡: several true/false flags for one thing's mode that can
  contradict each other become one state with clear changes between states (Robert Nystrom, *Game
  Programming Patterns*, "State", read 2026-12-10; the starter's smell list).
- **A wait is not a fix** ✅ tested in a real project (SIEGE): delays, retries and timers added to dodge an
  ordering problem pile up and hide the cause; in multiplayer, the host's pending waits are also lost when
  it leaves 🟡 (s&box docs, `networking/host-migration`, checked 2026-12-10; the `bug` skill). The
  starter's rule for host work is `docs/CODING_STANDARDS.md` §1.6 🟡.
- **Engine-free areas stay engine-free** 🟡: a folder of pure rules (a rules engine, a simulation, a
  bot's brain) listed in the starter's `EngineFreeFolders` fails a test if its code reaches for input,
  the clock, the scene, the network or live components, so tests, bots and balance runs keep working
  on it for years (the starter's own test runs on stand-in projects;
  `CODING_STANDARDS.md` §2).
- **Rules step in `OnFixedUpdate`, looks in `OnUpdate`** ✅ tested in a real project (SIEGE): a fixed
  step runs the same at any frame rate (s&box docs, `scene/components/component-methods`, checked
  2026-12-10; `CODING_STANDARDS.md` §1.3).
- **Leftover debug lines fail a test** (`NoDebugProbesLeft`) ✅ tested in a real project (SIEGE).

## 5. Unity habits in s&box code

**Is this real? Yes** ✅ tested in a real project (SIEGE). s&box's C# looks like Unity's but its API
is its own (components and scenes, networking attributes, time, logging, input), it allows only a
whitelist of .NET APIs, and it keeps changing. SIEGE's builder and its Codex helper both
fell back on Unity habits.

**Do the current s&box AI tools fix it? Partly.** Facepunch's own agent skill (installed from the
editor) and the docs servers let the model look APIs up, and a wrong name fails the editor's compile.
What they don't catch is code that **compiles but uses s&box the wrong or long way**: the wrong
lifecycle method, state lost on a hot reload, ownership or sync rules misread. That's where "simple
and correct" is won or lost (a real project (SIEGE), 2026-11-27).

**Fixes** (✅ tested in a real project (SIEGE) unless marked):
- **Installed XML and official API pages** for look-ups. Editor and documentation tools are optional (`SBOX.md` §2).
- **"s&box is not Unity: check APIs against the docs"** as a rule in `CLAUDE.md`.
- **Copy a use from our own code:** a prompt that needs an engine API names a file in the project
  that already uses it. Code proven on this engine version is the best example.
- **The Unity-names test** (`NoUnityOnlyNames` in the starter's `ArchitectureTests.cs`): it fails on
  `MonoBehaviour`, `Time.deltaTime`, `Debug.Log`, `Mathf`, `Quaternion`, `transform.position`,
  `Vector3.zero`, `Input.GetKey`, `[SerializeField]`, coroutines, Unity networking names and more.
  It checks common spellings. Review engine use even when the text checks pass.
- **The translation table** in `SBOX.md` (Unity name → s&box name).
- **More reviewers alone aren't the fix** 🔶: a reviewer with the same habits misses the same thing.

## 6. Saying "done" when it isn't

**Looks like:** "All done!" but the game doesn't start; the progress file says finished but the last
step died on the usage limit (a real project (SIEGE) saw it on 2026-11-26 ✅).

**Fixes** (✅ tested in a real project (SIEGE) unless marked): the report must carry proof and say what
the proof doesn't cover; the desk checks the commits, the review and `PROGRESS.md` against each other
([Workflow §7](WORKFLOW.md)) 🔶 (DESK in the evidence notes, prompted by the SIEGE lesson of
2026-11-26, no recorded independent trial of the new check). For unattended runs, a check that must pass before the run may end 🟡 (a `Stop`
hook or `/goal`, Claude Code docs, best practices, checked 2026-12-08).

## 7. Work lost to a cut-off

**Fixes** ✅ tested in a real project (SIEGE): big jobs save after every step; wrap up at about 85 to
90% of the allowance; no long jobs in plan mode (it can't save until the end); helpers (sub-agents)
save their own parts; the next session starts by checking for half-done work.

## 8. Over-building

**Looks like:** extra layers "for flexibility", settings nobody asked for, tests for cases that
can't happen, fixes for every nitpick a reviewer found.

**Fixes** (✅ tested in a real project (SIEGE) unless marked): left alone, Claude builds the smallest
thing that fits, so ask for more only when you want it 🟡; a seam (an interface with swappable parts)
only when the second part arrives; reviewers report real problems only and skip style, and findings
are checked before they're fixed (Claude Code docs: "a reviewer that's asked to find problems will
always find *something*").

## 9. Stale facts about tools

**Looks like:** an install step that no longer exists; a setting with an old name; a model that's
been replaced; advice from a video that was true a year ago.

**Fixes** (✅ tested in a real project (SIEGE) unless marked): look facts up in the tool maker's docs,
never from memory. Check source dates where present, rechecking missing dates now and others at one to three
months (✅ tested in a real project (the playbook) for the dates and rechecks; 🔶 for the timing); pin
tool-server versions; check new advice against `TURNED_DOWN.md` and the source before adopting it.

## 10. Going in circles

**Fixes** ✅ tested in a real project (SIEGE): corrected twice on the same thing → Esc, `/clear`, one
better prompt with what you learned; two failed fixes on one guess → test the guess, and if it holds,
say the approach may be wrong; a review that still finds Important problems after one re-review →
stop and tell the person (this is the light review; a full one runs up to three rounds:
`REVIEW.md`, 🔶).
**Record what didn't work** 🔶: the WRAP prompt and the `handoff` skill write down what was tried and
failed, and why, so a fresh session doesn't try it again and "two failed fixes" still counts across
sessions (Affaan Mustafa, ECC, `save-session`, read 2026-12-10).
