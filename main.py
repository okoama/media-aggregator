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
HEADERS = 