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
            id  )
        """
    )