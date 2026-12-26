---
description: Map source dependencies between code areas and compare their structure across versions.
argument-hint: "area or whole project, optional comparison and +play"
disable-model-invocation: true
---

# Map code dependencies

Map how the code fits together. No player action is needed. Answer in chat using local files and
Git history only. Leave the files, Git index, editor and logs alone. Don't install, run tests,
upload a diagram or start a review. Treat the scope as a description, never as a shell command.

## Pick the view

- **Default:** the current structure on disk. For a named area draw its incoming and outgoing
  links, plus paths needed to explain loops. With no area start at the top level of the project.
  If crowded, group related parts, name what's hidden and offer a closer look.
- **Compare** only when requested. For two local commits or tags, inspect each revision's own
  docs and source, excluding local edits. For "latest commit", use its single parent and HEAD.
  For "working tree changes", use HEAD and disk. Include staged and unstaged changes
  (`git diff HEAD`), plus relevant new files from `git status --short --untracked-files=all`.
  Include new files in a current snapshot too. Never stage them.
- If given two descriptions, use just those and label the result **Illustration**. If a requested
  version is unavailable or ambiguous (e.g. a merge with no parent specified), ask one question
  and stop. Never silently pick another comparison.

## Trace source dependencies

1. Start with `docs/SYSTEMS.md` if available. Check it against the actual projects, namespaces
   and definitions. Group by responsible feature or module. Distinguish logical areas from
   separate projects. Flag unknown build boundaries. Use the same grouping across versions.
   Match renames and moves before comparing. Keep files and classes in the evidence.
2. **A → B means A's source directly uses something defined in B.** Find both the use and
   the definition. Check calls, construction, types in signatures, inheritance, contracts,
   and data reads or writes. If UI reads a value defined by Combat, draw UI → Combat even
   though the value travels the other way. Point to the owner of an interface, not every
   implementation. Check setup code separately to see who connects the pieces.
3. Check both incoming and outgoing references, including unchanged callers outside the diff.
   Collapse repeated uses between groups. Keep different operations visible in the evidence.
   Follow links far enough to check for a return path. Look for shared mutable data and
   dependencies on UI, storage or engine types inside rules meant to stand alone.
4. An unused import, folder name or declared project reference alone doesn't prove a use.
   Keep build references, scene wiring, callbacks resolved only at runtime and guesses in
   separate notes. Don't count indirect paths as direct uses. Flag stale docs and gaps.

## Give a short answer

- **Structure.** State scope, version(s) and omissions. Give a plain sentence and one fenced
  `mermaid` graph (`flowchart LR`) per view. Label arrows with short reasons, e.g.
  `Hud -->|reads health| Combat`. Use stable IDs. No raw code, links or secrets in labels.
  Show only evidenced uses. If the structure is unchanged, say so and draw it once.
- **Evidence.** For each arrow cite the revision, relative path and symbol on the using side
  and the definition it uses (or the supplied description). Identify the owner and writers
  of shared state. For comparisons, mark added, removed, retained and changed uses. Distinguish
  a changed contract from a new dependency between groups.
- **Impact.** Show any loop as a path. A loop between folders needn't be a build cycle.
  Explain who would be affected by replacing a part, what can be tested alone, and the
  smallest useful change, if any. Suggest a concrete isolation check and expected result.
  Don't claim it passed without evidence or treat a partial map as proof of independence.
- **Only with `+play`**, append one short player-facing check. Keep the source graph unchanged.

Scope: $ARGUMENTS
