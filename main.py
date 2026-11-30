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
def fetch