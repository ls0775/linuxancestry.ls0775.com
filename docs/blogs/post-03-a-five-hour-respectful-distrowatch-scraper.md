# Writing a Five-Hour, Resume-Safe DistroWatch Scraper

**Tags:** linuxancestry, python, scraping, data, testing

Manually keeping more than a thousand Linux distributions up to date is impossible, yet DistroWatch's `robots.txt` declares `Crawl-Delay: 15`. Honouring a 15-second pause between requests means a full run of ~1,100 pages takes roughly five hours—long enough that Wi-Fi drops, closed laptops, or HTML quirks are guaranteed mid-run.

## Checkpointing every ten records with `--use-cache` and `--repair`

To make five-hour runs painless, I structured `scraper/` (`fetch_distros.py`, `transform_data.py`, `download_logos.py`, and `fetch_popularity.py` orchestrated by `update_distros.sh`) around strict recovery ([scraper/README.md](../../scraper/README.md)):

- Progress writes out to `distrowatch_cache.json` every 10 records, while failed pages are logged and kept out of the cache so re-running `./update_distros.sh --use-cache` skips completed distros cleanly.
- Passing `--repair` selectively re-fetches only incomplete records instead of restarting the full five-hour crawl.

Two real scraping bugs showed up against live DistroWatch pages: DistroWatch rejected default HTTP requests until `fetch_distros.py` sent an accepted `User-Agent`, and popularity rank extraction broke until adjusted to read the rank from the enclosing `<li>` element.

## Merging scrapes without erasing hand-curated fixes

Over months of tweaking `public/distros.json`, I fixed broken release dates, parent links, and typo-ridden descriptions by hand. Letting a fresh crawl clobber those edits was a non-starter, so `transform_data.py --merge` splits fields in two:

- **Curated fields (existing non-empty value wins):** `description`, `parent`, `start`, `name`, `icon`, `color`
- **Volatile fields (scraped non-empty value wins):** `status`, `stop`, `popularity`, `desktop`, `architecture`, `category`, `origin`, `based_on`, `url`

If a previously discontinued distribution comes back to `Active`, the merger clears its stale `stop` date automatically. Before writing `public/distros.json`, it also walks every `parent` pointer to break any cycles so `d3.stratify()` cannot crash the frontend—backed by `pytest` unit tests covering date sanitizing, parent normalization, and merge rules.

Next: [Refreshing to 1,195 Distros and Hardening for Public Release](./post-04-refreshing-to-1195-distros-and-hardening-for-public-release.md)

**Last updated:** 2026-09-26
