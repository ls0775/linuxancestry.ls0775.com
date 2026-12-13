# Making a Dense 1,100-Node Tree Readable at Every Zoom Level

**Tags:** linuxancestry, d3, svg, ui, visualization, design

Once all ~1,100 distributions rendered smoothly, opening the full tree still felt like staring at overlapping confetti. Labels collided with neighbours, tiny dots were hard to click, and selecting a lineage left the camera zoomed onto one corner instead of showing the whole family branch.

## Showing fewer labels until you actually zoom in

I started by simplifying the surrounding chrome to follow [docs/design.md](../design.md)—warm off-white canvas, dark grey ink, zero drop shadows—and extracting shared lineage, layout, and culling helpers (`src/utils/lineage.ts`, `src/utils/labelCulling.ts`, `src/utils/theme.ts`) so `FamilyTree` and `RadialTree` stopped drifting apart.

To fix the text wall on load:

- **Two-tier zoom labels:** At initial fit scale, only the top 50 distributions by popularity keep permanent labels visible (`labelCulling.ts`), culling collisions dynamically and revealing more names automatically as you zoom closer.
- **Fit the lineage, not just the dot:** Opening the timeline now frames the entire tree cleanly, and clicking a distribution fits its parent-and-child branch to the viewport rather than zooming blindly onto a single coordinate.
- **Better hit targets & hollow rings:** Enlarged transparent click hit-targets across both tree views and switched discontinued distributions to muted hollow rings so active families pop visually without bright clutter.

## Medallions, radial upright logos, and WYSIWYG SVG export

Turning logos into crisp icons inside D3 surfaced three visual bugs right away:

1. **Square logos clipped inside small circles.** Enlarged the circular medallion masks so square project logos fit cleanly inside without losing their corners.
2. **Logos spun upside down in radial mode.** Radial branches point in every direction around 360 degrees; rotating medallions back upright kept every distribution logo legible on the bottom half of the circle.
3. **Exported SVGs missed the live viewport.** `svgExport.ts` originally dumped unstyled or uncropped SVG trees rather than capturing what you framed on screen, fixed by serializing the active viewport state directly.

Next: [Writing a Five-Hour, Resume-Safe DistroWatch Scraper](./post-03-a-five-hour-respectful-distrowatch-scraper.md)

**Last updated:** 2026-09-26
