# Mengzhe Geng — Academic Website

This repository contains the Jekyll source for Mengzhe Geng’s academic website.

The site uses the [Academic Pages](https://github.com/academicpages/academicpages.github.io) template. Its theme license and notice are in [LICENSE](LICENSE).

To preview locally, install the gems listed in `Gemfile` and run `bundle exec jekyll serve`. Production builds use `https://mengzhegeng.com`.

## Visitor statistics

The footer displays aggregate statistics from two sources. GitHub Actions fetches the numbers before the Jekyll build. The generated JSON files are excluded from Git, and the credentials are stored in GitHub Actions secrets.

- **Statable** provides the last seven days, all recorded days, and a seven-day location breakdown. It deduplicates within each day, so someone who returns on a different day may count again. The browser tag is in `_includes/head/custom.html`. `scripts/fetch_statable_visitor_count.py` uses `STATABLE_API_KEY` to generate `_data/statable_visitor_count.json`.
- **Cloudflare Web Analytics** provides browser visits and the number of visits by country over the trailing seven days. A Cloudflare visit starts from another site or a direct link. Enable Web Analytics for `mengzhegeng.com` with automatic injection. The Canada notice disables beacon injection. `scripts/fetch_cloudflare_visitor_count.py` uses `CLOUDFLARE_ANALYTICS_API_TOKEN` with **Account Analytics Read** for the site's account and writes `_data/cloudflare_visitor_count.json`. If the dedicated secret is absent, the workflow uses the deployment token when it has analytics read access.

The footer displays an unavailable state when a provider's total is missing. Cloudflare's browser visit count and Statable's daily visitor count measure different activity.
