# Interactive visualization deviations from the calm-light prose system

`docs/design.md` defines a reusable calm-light design system for plain single-column static prose sites ("no animation", "no borders-as-boxes", "only transition `text-decoration-color`"). Linux Ancestry is a full-viewport interactive D3 genealogy of ~1,200 distributions, so we deliberately deviate in three bounded ways: floating control surfaces (`.panel`) use a 1 px hairline border (`--rule`) over `--bg` to separate controls from the canvas underneath; user-triggered camera, lineage-focus, and year-scrubbing updates use smooth D3 transitions (plus subtle colour/border transitions on `.textbtn`/`.field`) so users keep spatial orientation; and initial first paint still renders at 0 ms with zero entrance animation while `prefers-reduced-motion: reduce` collapses all D3 and CSS transitions to 0 ms.

## Considered Options

- **Strict static compliance (no D3 transitions, no `.panel` hairlines)**: Rejected because instant camera snaps on a 1,200-node canvas cause spatial disorientation when focusing a lineage or resetting zoom, and borderless floating controls bleed into underlying tree lines.
- **Fork `docs/design.md`**: Rejected so `docs/design.md` stays a clean shared reference synced from `ls0775/ls0775.com` while project-specific exceptions live here.

## Consequences

- Code reviews treat `.panel` hairlines and user-triggered D3 transitions as approved exceptions rather than design-system violations.
- Any entrance animation on initial mount or any transition that ignores `prefers-reduced-motion: reduce` remains a violation.
