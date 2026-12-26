# Choosing the model and effort

Claude: every next step you give names the **where**, the **model** and the **effort**. Pick them for
the task in front of you with the method below, using today's options from the snapshot. **If the
snapshot is more than a month old, check the sources under §2 first,** tell the person
what changed, and write a submission so this page gets updated.

## 1. The method

1. **What kind of job is it?** Find it in the table in §3.
2. **How costly is a mistake?** Raise the effort when getting it right depends on cases that are
   easy to overlook: a bug in code nobody remembers, a change that touches many places, anything
   hard to undo (saved data, network messages, the project's foundations). 🟡
3. **How much allowance is left?** On Pro, near the limit, prefer a smaller step at the same effort
   over the same step at lower effort, and wrap up before starting something big.
   ✅ tested in a real project (SIEGE)
4. **Lower it** for quick back-and-forth where the person checks every result anyway: brainstorming,
   a first sketch, a small rename. 🟡
5. **`max` is for one hard problem,** in that session only. On ordinary work it overthinks and costs
   more for an answer no better than `high`. ✅ tested in a real project (SIEGE) for the cost (one
   audit at `max` used a whole 5-hour window); 🟡 for the rest

*Source for 🟡: Claude Code docs, "Best practices", "Change the model and effort". Checked 2026-12-08.*

## 2. Today's snapshot (checked 2026-12-22)

- **Models:** Claude **Opus 5.6** (the strongest everyday model), **Sonnet 5.6** (cheaper, good for
  routine work), **Haiku 5.5** (lightest, good for simple helper jobs), **Fable 5.2** (a top-tier
  model; Pro's allowance doesn't include it: it runs only on usage credits, paid on top of the
  plan, and the `/model` picker says "Requires usage credits", so don't make it a default on Pro).
- **Claude Code on Pro:** the default model is Opus 5.6. Effort levels are `low`, `medium`, `high`,
  `xhigh` and `max`; current models start at `medium`. Set with `/effort <level>`.
- **The Claude app (Projects and chats):** the model menu next to the send button has the model and
  an **Effort** setting. Thinking is always on for the current models; to make Claude think less,
  lower the effort. In the new kind of Project, **Project settings → General** sets both for new
  threads, and a running thread has its own model picker (`OPS_MANAGER.md` §5).
- **Pro allowance:** shared between the app and Claude Code (5-hour window plus weekly cap). Higher
  effort uses it faster.
- **Bigger plans, if the person has one:** **Max** gives five times Pro's usage, every five hours
  and every week. **Ultra** gives ten times Pro's usage every week, with no 5-hour limit once the
  account is verified. Both include Fable, for up to half of the weekly limit, and Fable uses the
  limit faster than the other models. The same defaults and effort levels apply. With two strong
  models on one plan, a review's helpers can run on the one that didn't write the work
  (`REVIEW.md`, "A second model's read", 🔶). This guide's advice is sized for Pro.

*Sources: Claude Code docs, "Model configuration" (code.claude.com/docs/en/model-config) and "Best
practices"; Claude support, "Change the model, effort, and thinking settings" (support.claude.com
article 8664678), "Claude Fable models on your plan" (article 15424964) and "Use Claude Code with
your Pro, Max, or Ultra plan" (article 11145838); Anthropic's pricing page (claude.com/pricing).
Checked 2026-12-22.*

## 3. What to use for what

| Job | Where | Model | Effort | Label |
|---|---|---|---|---|
| Everyday desk talk: "what's next?", checking a report, a setup step | Project chat | Opus | Medium (default) | 🔶 |
| Folding game notes, planning a milestone, a design review, an intent review | Project chat (new thread) | Opus | High | 🔶 |
| A quick question or rewording | Project chat | Sonnet | Low or Medium | 🔶 |
| The first foundation session, planning a big milestone, an audit, a retro, a survey | Claude Code | Opus | `xhigh` | ✅ tested in a real project (SIEGE) for planning and audits; 🔶 for the rest |
| A normal build session | Claude Code | Opus | `high` on Pro; `xhigh` if the allowance allows | 🔶 (a real project (SIEGE) builds at `xhigh` ✅ and often hits the weekly limit) |
| A small, clear job (a number, a rename, a doc fix) | Claude Code | Opus | `medium` | 🟡 |
| One really hard bug that two attempts haven't fixed | Claude Code | Opus | `max`, this session only | 🟡 |
| Helper jobs inside a session (searches, doc look-ups) | Claude Code helpers | Sonnet or Haiku | (the helper's default) | ✅ tested in a real project (SIEGE) for Sonnet; 🟡 for Haiku |

## 4. How to write it in a step

- `Claude Code · Opus · /effort high`
- `This Project, new thread · Opus · Effort: High`
- `This chat · Sonnet · Effort: Low`

When it differs from the last step, say so ("switch to Opus first: `/model opus`").

## 5. Re-checking this page

Re-check when the snapshot date is more than a month old, when Anthropic releases a new model, or
when the person changes plan. Read the sources named under §2, update the person, and add a
submission (`submissions/TEMPLATE.md`) with what changed, so the next project gets it.
