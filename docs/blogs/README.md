# Linux Ancestry Journal

Notes from building [linuxancestry.ls0775.com](https://linuxancestry.ls0775.com/), an interactive D3 family tree of Linux distributions from 1991 to now. Published at `https://ls0775.github.io/linuxancestry/`.

For setup and scraper details, see [README.md](../../README.md) and [scraper/README.md](../../scraper/README.md).

## Posts

| # | Post | Date |
|---|---|---|
| 01 | [Drawing 1,100 Linux Distros in D3 Without Redrawing the Tree](./post-01-drawing-1100-linux-distros-in-d3-without-redrawing.md) | 2026-02-20 |
| 02 | [Making a Dense 1,100-Node Tree Readable at Every Zoom Level](./post-02-making-a-dense-tree-readable-at-every-zoom-level.md) | 2026-09-26 |
| 03 | [Writing a Five-Hour, Resume-Safe DistroWatch Scraper](./post-03-a-five-hour-respectful-distrowatch-scraper.md) | 2026-09-26 |
| 04 | [Refreshing to 1,195 Distros and Hardening for Public Release](./post-04-refreshing-to-1195-distros-and-hardening-for-public-release.md) | 2026-09-28 |

## Adding a Post

Run `./scripts/new-blog-post.sh <slug> "<Title>" [YYYY-MM-DD]` to scaffold the next numbered post and add a row to the table above. [`.github/workflows/blog-check.yml`](../../.github/workflows/blog-check.yml) checks numbering, index links, and `**Tags:**` on every push, requires a post (or `no-blog` label) on PRs changing `src/`, `scraper/`, or `docs/design.md`, and records uncovered direct-to-`master` changes on a rolling `blog-queue` issue unless `[skip-blog]` is in the commit message.
