# Drawing 1,100 Linux Distros in D3 Without Redrawing the Tree

**Tags:** linuxancestry, d3, react, svg, visualization, linux

DistroWatch has tracked the Linux distribution family tree for decades, mostly as static diagrams or a massive pre-rendered SVG. I wanted to explore those relationships interactively—filtering by family, jumping between years with a slider, and tracing parents and descendants—so I built [linuxancestry.ls0775.com](https://linuxancestry.ls0775.com/) on top of React and D3.

## Building two views without tearing down the DOM

`App.tsx` loads a cached `public/distros.json` dataset and passes it to either `FamilyTree.tsx` (a horizontal timeline where X is release year) or `RadialTree.tsx` (where distance from the centre marks the year).

With roughly 1,100 distributions on screen, rebuilding SVG nodes from scratch on every zoom step or click feels sluggish immediately. Instead, both D3 components create the SVG structure once and mutate attributes, transforms, and highlights in place when you pan, scrub the timeline slider, or highlight a lineage.

Every distribution attaches under a single virtual `"Linux"` root. Whenever a search or year filter hides an ancestor, its surviving child distributions re-attach directly to that root instead of silently disappearing from the tree.

## Organizing lanes, cleanup, and what got cut

Early passes looked cluttered as branches crisscrossed vertically, and scrubbing years by hand was easy to lose track of. Along the way, I reshaped three parts of the initial build:

- **Horizontal family lanes & sticky year axis:** Grouped Slackware, Debian, Red Hat, and other major lineages into distinct vertical bands in timeline view, added a sticky year header across the top, and wired automatic camera panning during timeline playback.
- **Grammar & lookup fixes under the hood:** Cleaned up punctuation and phrasing across 592 distro descriptions, hardened ambiguous release date parsing, optimized recursive lineage lookups, and added keyboard navigation inside the search dropdown.
- **Cutting fragile video export:** Early experiments with browser-side video export proved flaky across browsers and added maintenance weight for little value, so I removed video export altogether and kept focus on interactive speed and crisp SVG export.

Next: [Making a Dense 1,100-Node Tree Readable at Every Zoom Level](./post-02-making-a-dense-tree-readable-at-every-zoom-level.md)

**Last updated:** 2026-02-20
