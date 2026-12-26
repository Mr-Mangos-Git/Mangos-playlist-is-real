# <GAME>: assets we didn't make

The builder records every outside or AI-assisted asset, including cloud packages, with a row in
the change that introduces it (`docs/CODING_STANDARDS.md` §1.2). Give each row a stable ID.
For a cloud install, include the steps to restore it on a new PC. Keep sensitive licence evidence
private and record where the owner can retrieve it. To trace an addition later, look for the
first appearance of its unique ID in `git log --reverse -S "<row ID>" -- docs/ASSETS.md`.

| ID and file or package | Source, author, version and date | Rights, evidence and limits | Required credit text | AI contribution and tool | Target and keep, replace or hold | Restore steps |
|---|---|---|---|---|---|---|
| <stable ID and path> | <source link and revision> | <terms link and receipt location> | <exact text or none> | <what or none> | <per target, pending until verified> | <where to get the same version> |

## Before sharing a build

Use one dated record per route and build. Record the reviewer, date, target, revision, terms checked,
evidence and decision. The notes below use Facepunch docs at `9ac735b`, checked 2026-12-26.
Recheck current terms at release. This list helps with a review and grants no rights.

- [ ] **Every route** — compare the actual file list with the approved list. Include code-only paths,
  dependencies and credits. On a clean machine check a code-loaded asset works. Check permissions
  for this audience, target, modification and distribution. Missing files or unclear rights block
  sharing until resolved. Honour credits and any required AI disclosures.
- [ ] **Remote playtest** — follow `docs/TESTING.md` §6. Include unused compiled files in the
  review and account for downloads and caches.
- [ ] **s&box or Workshop** — check `publishing_preview` and the wizard for omissions and warnings.
  Review the final package and credits before the owner publishes. For the
  [Play Fund](https://sbox.game/dev/doc/getting-started/monetization.md), confirm permission for
  all content, eligibility and quality requirements. Application and approval are separate steps.
- [ ] **Standalone** — follow [Facepunch’s export terms](https://sbox.game/dev/doc/exporting.md).
  Verify individual Valve approval and a Facepunch standalone licence **before distribution**.
  Replace default Human and retired Citizen models and their clothing before shipping. Check the
  content survey and the exported files. Release on Steam first or alongside any other storefront.

Try the checklist on one licensed asset, one unknown source, a default player model and one asset
referenced only in code. Confirm the licensed use covers this route, hold the unknown, block
standalone shipment of the default model and catch the code-only asset if the package omits it.
