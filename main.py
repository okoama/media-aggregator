# APIS Libarary imports
import argparse
import os
import sqlite3
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
import requests

LASTFM_URL = "https://ws.audioscrobbler.com/2.0/"
LETTERBOXD_RSS = "https://letterboxd.com/{user}/rss/"
NS = {"letterboxd": "https://letterboxd.com", "tmdb": "https://themoviedb.org"}
HEADERS = {"User-Agent": "media-aggregator/0.1"}

# database creation

def init_db(path):
    conn = sqlite3.connect(path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS media (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            source      TEXT NOT NULL,   -- 'lastfm', 'letterboxd', ...
            media_type  TEXT NOT NULL,   -- 'music', 'film', 'book'
            title       TEXT NOT NULL,
            creator     TEXT,            -- artist / director / author
            consumed_at TEXT,            -- ISO 8601 date or datetime
            rating      REAL,
            username    TEXT NOT NULL,
            UNIQUE (source, username, title, creator, consumed_at)
        )
        """
    )
    conn.commit()
    return conn

def save(conn, rows):
    # Inserts rows, skips duplicates and returns number of new rows
    before = conn.total_changes
    conn.executemany(
        """
        INSERT OR IGNORE INTO media
            (source, media_type, title, creator, consumed_at, rating, username)
        VALUES (:source, :media_type, :title, :creator, :consumed_at, :rating, :username)
        """,
        rows,
    )

    conn.commit()
    return conn.total_changes - before


# Last.fm
def fetch_lastfm(username, api_key, max_pages=5):
    rows = []
    for page in range(1, max_pages + 1):
        resp = requests.get(
            LASTFM_URL,
            params={
                "method": "user.getrecenttracks",
                "user": username,
                "api_key": api_key,
                "format": "json",
                "limit": 200,
                "page": page,
            },
            headers=HEADERS,
            timeout=15,
        )
        data = resp.json()
        if "error" in data:
            raise RuntimeError(f"Last.fm error: {data.get('message')}")

        recent = data["recenttracks"]
        for t in recent["track"]:
            if t.get("@attr", {}).get("nowplaying"):
                continue # currently playing has no timestamp yet
            played = datetime.fromtimestamp(int(t["date"]["uts"]), tz=timezone.utc)
            rows.append(
                {
                    "source": "lastfm",
                    "media_type": "music",
                    "title": t["name"],
                    "creator": t["artist"]["#text"],
                    "consumed_at": played.isoformat(),
                    "rating": None,
                    "username": username,
                }
            )

        if page >= int(recent["@attr"]["totalPages"]):
            break
    return rows

# letterboxd
def fetch_letterboxd(username):
    resp = requests.get(
        LETTERBOXD_RSS.format(user=username), headers=HEADERS, timeout=15
    )
    resp.raise_for_status()
    root = ET.fromstring(resp.content)

    rows = []
    for item in root.iter("item"):
        film = item.findtext("letterboxd:filmTitle", namespaces=NS)
        if not film:
            continue # list non film items
        year = item.findtext("letterboxd:filmYear", namespaces=NS)
        rating = item.findtext("letterboxd:memberRating", namespaces=NS)
        rows.append(
            {
                "source": "letterboxd",
                "media_type": "film",
                "title": f"{film} ({year})" if year else film,
                "creator": None,
                "consumed_at": item.findtext("letterboxd:watchedDate", namespaces=NS),
                "rating": float(rating) if rating else None,
                "username": username,
            }
        )
    return rows

# trends
def show_trends(conn):
    # prints simple trend reports from the database
    print("\nItems per month (last 12 months with data)")
    rows = conn.execute(
        """
        SELECT substr(consumed_at, 1, 7) AS month, media_type, COUNT(*)
        FROM media
        WHERE consumed_at IS NOT NULL
        GROUP BY month, media_type
        ORDER BY month DESC, media_type
        LIMIT 24
        """
    ).fetchall()

    for month, mtype, n in rows:
        print(f" {month} {mtype:<6} {n}")

    print("\nTop 5 artists")
    rows = conn.execute(
        """
        SELECT creator, COUNT(*) AS plays
        FROM media
        WHERE media_type = 'music' AND creator IS NOT NULL
        GROUP BY creator
        ORDER BY plays DESC
        LIMIT 5
        """
    ).fetchall()

    for creator, plays in rows:
        print(f" {plays:>4} {creator}")

    print("\nAverage film rating by month")
    rows = conn.execute(
        """
        SELECT substr(consumed_at, 1, 7) AS month,
            ROUND(AVG(rating), 2), COUNT(*)
        FROM media
        WHERE rating IS NOT NULL AND consumed_at IS NOT NULL
        GROUP BY month
        ORDER BY month DESC
        LIMIT 12
        """
    ).fetchall()

    for month, avg, n in rows:
        print(f" {month} avg{avg} ({n} films)")

# command line
def build_parser():
    p = argparse.ArgumentParser(description="Aggregate your media history.")
    p.add_argument("--lastfm", metavar="USER", help="Last.fm username")
    p.add_argument("--letterboxd", metavar="USER", help="Letterboxd username")
    p.add_argument("--trends", action="store_true", help="Show trend reports")
    p.add_argument("--db", default="media.db", help="SQLite file (default: media.db)")
    return p


def main():
    args = build_parser().parse_args()
    if not (args.lastfm or args.letterboxd or args.trends):
        print("Give at least one of: --lastfm or --letterboxd")
        sys.exit(1)

    conn = init_db(args.db)

    if args.lastfm:
        key = os.environ.get("LASTFM_API_KEY")
        if not key:
            print("Set LASTFM_API_KEY first (free at last.fm/api)")
            sys.exit(1)
        try:
            new = save(conn, fetch_lastfm(args.lastfm, key))
            print(f"Last.fm: {new} new tracks saved")
        except (requests.RequestException, RuntimeError) as e:
            print(f"Last.fm failed: {e}")

    if args.letterboxd:
        try:
            new = save(conn, fetch_letterboxd(args.letterboxd))
            print(f"Letterboxd: {new} new films saved")
        except (requests.RequestException, ET.ParseError) as e:
            print(f"Letterboxd failed: {e}")

    if args.trends:
        show_trends(conn)

    conn.close()

if __name__ == "__main__":
    main()