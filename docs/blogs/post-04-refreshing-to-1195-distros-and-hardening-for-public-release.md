# Refreshing to 1,195 Distros and Hardening for Public Release

**Tags:** linuxancestry, python, security, scraping, testing, linux

With the five-hour crawler stabilized and UI tests green, I ran a full refresh of DistroWatch and prepped the repository to live publicly at [github.com/ls0775/linuxancestry.ls0775.com](https://github.com/ls0775/linuxancestry.ls0775.com).

## Growing the tree from 1,099 to 1,195 distros

The September crawl grew `public/distros.json` from `1,099` to `1,195` Linux distributions while updating `fetch_popularity.py` to pull rankings from DistroWatch's "Last 6 months" page-hit table. Since the initial fit-scale tree view only displays labels for the top 50 distributions, tying popularity to recent 6-month hits keeps the default labels relevant rather than frozen in past years.

To avoid runtime reliance on DistroWatch.com (and broken images when third-party links disappear), `download_logos.py` caches every logo locally under `public/logos/` so the Azure Static Web App serves everything self-contained.

## Fixing HTML extraction and making tests offline-safe

During the refresh, I spotted missing or truncated descriptions on several distribution pages. Fixing extraction inside `fetch_distros.py` was straightforward, yet testing scraper edge cases against live pages is slow and brittle.

I split HTML page parsing out into pure functions covered by `scraper/tests/test_fetch_distros.py`, letting `pytest` verify edge-case HTML parsing offline in milliseconds. Rounding out the public release, I cleaned up root documentation, added Dependabot and security hardening checks from a public-repo review, and locked the React/Python stack inside a reproducible Dev Container.

**Last updated:** 2026-09-28
