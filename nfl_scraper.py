"""
Created 11/13/2025

@author: Kelby Mace
"""

import argparse
import csv
import logging
import os
import re
import sys
import time
from typing import List, Dict, Optional
import pandas as pd
import requests
from bs4 import BeautifulSoup, Comment

#!/usr/bin/env python3
"""
scrape_nfl_pfr.py

Scrapes NFL game-level data from Pro-Football-Reference (years/YYYY/games.htm)
for a range of seasons and writes a CSV.

Requirements:
    pip install requests beautifulsoup4 pandas

Usage:
    python scrape_nfl_pfr.py --start 2015 --end 2023 --out nfl_games.csv
"""



BASE_URL = "https://www.pro-football-reference.com"
HEADERS = {
        "User-Agent": "Mozilla/5.0 (compatible; DataCollector/1.0; +https://example.com)"
}
DEFAULT_SLEEP = 3.0
MAX_RETRIES = 3
RETRY_BACKOFF = 2.0


def fetch_url(url: str, sleep: float = DEFAULT_SLEEP) -> Optional[str]:
        tries = 0
        while tries < MAX_RETRIES:
                try:
                        r = requests.get(url, headers=HEADERS, timeout=15)
                        if r.status_code == 200:
                                time.sleep(sleep)
                                return r.text
                        logging.warning("Bad status %s for %s", r.status_code, url)
                except requests.RequestException as e:
                        logging.warning("Request failed (%s), retrying: %s", e, url)
                tries += 1
                time.sleep(RETRY_BACKOFF * tries)
        logging.error("Failed to fetch URL after %s tries: %s", MAX_RETRIES, url)
        return None


def _unwrap_commented_table(soup: BeautifulSoup, table_id: str) -> Optional[BeautifulSoup]:
        # Sometimes PFR places the table inside an HTML comment; search comments for the table HTML.
        comments = soup.find_all(string=lambda text: isinstance(text, Comment))
        for c in comments:
                if f'id="{table_id}"' in c:
                        try:
                                commented_soup = BeautifulSoup(c, "html.parser")
                                tbl = commented_soup.find("table", id=table_id)
                                if tbl:
                                        return tbl
                        except Exception:
                                pass
        # fallback: try to find table directly
        tbl = soup.find("table", id=table_id)
        return tbl


def parse_games_table(html: str, season: int) -> List[Dict]:
        soup = BeautifulSoup(html, "html.parser")
        table = _unwrap_commented_table(soup, "games")
        if table is None:
                logging.error("Could not locate games table for season %s", season)
                return []

        # Extract header column keys using data-stat attributes when present
        header_cells = table.find("thead").find_all("tr")[-1].find_all(["th", "td"])
        headers = []
        for th in header_cells:
                data_stat = th.get("data-stat")
                if data_stat:
                        headers.append(data_stat)
                else:
                        headers.append(th.get_text(strip=True))

        rows = []
        for tr in table.find("tbody").find_all("tr"):
                if tr.get("class") and "thead" in tr.get("class"):
                        continue  # skip separator rows inside tbody
                # Some rows may be blank or notes
                cells = tr.find_all(["th", "td"])
                if not cells:
                        continue
                row_data = {}
                for i, cell in enumerate(cells):
                        col_key = headers[i] if i < len(headers) else f"col{i}"
                        # Prefer the data-stat attribute for consistency
                        key = cell.get("data-stat") or col_key
                        text = cell.get_text(strip=True)
                        # Try to capture boxscore link if present
                        link = cell.find("a")
                        href = None
                        if link and link.has_attr("href"):
                                href = BASE_URL + link["href"] if link["href"].startswith("/") else link["href"]
                        # Store both text and link if boxscore or team
                        if key in ("boxscore_word", "boxscore"):
                                row_data["boxscore_url"] = href
                        if key in ("winner", "winner_name"):
                                row_data["winner"] = text
                        elif key in ("loser", "loser_name"):
                                row_data["loser"] = text
                        else:
                                row_data[key] = text
                        if href and ("boxscore" in (href or "")):
                                row_data["boxscore_url"] = href
                row_data["season"] = season
                rows.append(row_data)
        logging.info("Parsed %d rows for season %s", len(rows), season)
        return rows


def scrape_range(start: int, end: int, sleep: float = DEFAULT_SLEEP) -> List[Dict]:
        all_games = []
        for season in range(start, end + 1):
                url = f"{BASE_URL}/years/{season}/games.htm"
                logging.info("Fetching season %s from %s", season, url)
                html = fetch_url(url, sleep=sleep)
                if not html:
                        logging.error("Skipping season %s due to fetch failure", season)
                        continue
                games = parse_games_table(html, season)
                if not games:
                        logging.warning("No games parsed for season %s", season)
                all_games.extend(games)
        return all_games


def normalize_and_save(rows: List[Dict], out_path: str):
        if not rows:
                logging.error("No data to write.")
                return
        # Normalize keys across rows
        all_keys = set()
        for r in rows:
                all_keys.update(r.keys())
        # Convert to DataFrame for convenient CSV/JSON output
        df = pd.DataFrame(rows, columns=sorted(all_keys))
        # Try to coerce common numeric columns
        for col in ["pts_win", "pts_lose", "winner_pts", "loser_pts", "PtsW", "PtsL"]:
                if col in df.columns:
                        df[col] = pd.to_numeric(df[col], errors="coerce")
        df.to_csv(out_path, index=False)
        logging.info("Wrote %d rows to %s", len(df), out_path)


def parse_args():
        p = argparse.ArgumentParser(description="Scrape NFL game data (Pro-Football-Reference)")
        p.add_argument("--start", type=int, required=True, help="Start season (e.g. 2015)")
        p.add_argument("--end", type=int, required=False, help="End season (inclusive). If omitted, equals start.")
        p.add_argument("--out", type=str, default="nfl_games.csv", help="Output CSV file path")
        p.add_argument("--sleep", type=float, default=DEFAULT_SLEEP, help="Seconds to sleep between requests")
        p.add_argument("--quiet", action="store_true", help="Reduce logging output")
        return p.parse_args()


def main():
        args = parse_args()
        if args.quiet:
                logging.basicConfig(level=logging.ERROR)
        else:
                logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
        start = args.start
        end = args.end if args.end is not None else args.start
        if end < start:
                logging.error("End season must be >= start season")
                sys.exit(1)
        rows = scrape_range(start, end, sleep=args.sleep)
        normalize_and_save(rows, args.out)


if __name__ == "__main__":
        main()