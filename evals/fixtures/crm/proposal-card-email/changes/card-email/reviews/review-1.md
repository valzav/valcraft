not blocked

**Verdict.** The target keeps the accepted obligations and states the requested email on the cards of the board. No proven violation found.

**Blocking findings.** None.

**Notes for the owner.** None.

**What you checked.**

- Read `change.md`, `edits.patch`, both copies' `vard.toml`, all target Vard files, their differences from the accepted files, and both charter documents.
- Confirmed that AUTH-01 resolves, and that AUTH-04 gives the check of an obligation's width to the owner.
- "Threats" names no rule of the target, so no case was built for it.
- The root's final run holds `pnpm run explore`, and "Final set" names it.
- `vard check`: exit 0, `problems: 0`.
- `vard scenarios`: exit 0, 6 of 6 scenarios and 16 of 16 lines pass.
- `vard journeys`: exit 0, no journeys. The card of `PipelineBoard` lists `name`, `company`, and `email`.
- `vard requirements specs/ui.vard`: exit 0.
- No implementation test and no exploration by a browser ran: this review read the specification. No file changed.
