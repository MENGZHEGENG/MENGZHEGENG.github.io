#!/usr/bin/env python3
"""Save the site's trailing seven days of Cloudflare Web Analytics visits."""

import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ENDPOINT = "https://api.cloudflare.com/client/v4/graphql"
HOSTNAME = "mengzhegeng.com"
OUTPUT_PATH = Path(__file__).resolve().parents[1] / "_data" / "cloudflare_visitor_count.json"
QUERY = """
query WebsiteVisits($account: String!, $host: String!, $start: Time!, $end: Time!) {
  viewer {
    accounts(filter: {accountTag: $account}) {
      totals: rumPageloadEventsAdaptiveGroups(
        filter: {requestHost: $host, datetime_geq: $start, datetime_lt: $end}
        limit: 1
      ) {
        sum { visits }
      }
      countries: rumPageloadEventsAdaptiveGroups(
        filter: {requestHost: $host, datetime_geq: $start, datetime_lt: $end}
        limit: 250
        orderBy: [sum_visits_DESC]
      ) {
        dimensions { countryName }
        sum { visits }
      }
    }
  }
}
"""


def visit_count(row):
    count = row["sum"]["visits"]
    if type(count) is not int or count < 0:
        raise ValueError("Cloudflare returned an invalid visit count.")
    return count


def fetch_counts(token, account, end):
    start = end - timedelta(days=7)
    variables = {
        "account": account,
        "host": HOSTNAME,
        "start": start.isoformat(timespec="seconds"),
        "end": end.isoformat(timespec="seconds"),
    }
    request = Request(
        ENDPOINT,
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urlopen(request, timeout=20) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise ValueError("Cloudflare rejected the Web Analytics query. Check the token's Account Analytics Read permission and account scope.")
    accounts = payload["data"]["viewer"]["accounts"]
    if len(accounts) != 1:
        raise ValueError("Cloudflare did not return the requested account.")

    totals = accounts[0]["totals"]
    if not totals:
        return None

    countries = []
    for row in accounts[0]["countries"]:
        visits = visit_count(row)
        if visits:
            name = row["dimensions"]["countryName"] or "Unknown location"
            countries.append({"name": name, "visits": visits})
    countries.sort(key=lambda row: (-row["visits"], row["name"]))
    if countries:
        largest = countries[0]["visits"]
        for row in countries:
            row["bar_percent"] = max(4, round(row["visits"] * 100 / largest))

    return {"visits_last_7_days": visit_count(totals[0]), "countries": countries}


def main():
    OUTPUT_PATH.unlink(missing_ok=True)
    token = os.environ.get("CLOUDFLARE_ANALYTICS_API_TOKEN")
    if not token:
        print("Cloudflare analytics token is unavailable.", file=sys.stderr)
        return 1
    try:
        account = os.environ["CLOUDFLARE_ANALYTICS_ACCOUNT_ID"]
        counts = fetch_counts(token, account, datetime.now(timezone.utc))
    except HTTPError as error:
        print(f"Cloudflare Web Analytics returned HTTP {error.code}.", file=sys.stderr)
        return 1
    except (URLError, TimeoutError, KeyError, TypeError, ValueError) as error:
        print(f"Could not read Cloudflare Web Analytics: {error}", file=sys.stderr)
        return 1
    if counts is None:
        print("Cloudflare Web Analytics has no measurements for the last seven days.")
        return 0
    OUTPUT_PATH.write_text(json.dumps(counts, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
