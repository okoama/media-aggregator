# Media Aggregator
A CLI application that aggregates music and film history from Last.fm and Letterboxd into one local SQLite database, so everything can be seen in one place.

## The Problem
The data of different forms of media are scattered across many different apps: music in Last.fm, films in Letterboxd, etc. Each app only shares data with itself, making it hard to see the full picture or spot trend. This project aims to pull all that data in one spot that can be easily seen, organized and fetched.

## How It Works
1. Fetches history (Last.fm with REST.API, Letterboxd with its public RSS feed)
2. Normalizes each item into one format (source, media, title, creator, date and rating)
3. Saves it to a local SQLite database(media.db)
4. Reports trend from the saved data with `--trends`

![System diagram](docs/system_diagram.jpeg)

## Tech Stack
- **Language:** Python 3.8+
- **Libraries:** requests, argparse, sqlite3, json, datetime, xml.etree.ElementTree, datetime, os, sys
- **External tools:** Last.fm REST API, Letterboxd RSS Feed
- Data storage: SQLite

## Setup
This should be done after Python 3.8 or newer and Git are installed.
1. Clone the repo and enter it
```
git clone https://github.com/okoama/media-aggregator
cd media-aggregator
```
2. Create a virtual envirnoment
   `
   python3 -m venv venv
   source venv/bin/activate
   `
3. Install dependencies
   `
   pip install -r requirements.txt
   `
4. Get Last.fm API key
   Create free API account at https://www.last.fm/api/account/create, then set key as an envirnoment variable
   `
   export LASTFM_API_KEY=your_key_here # Mac/Linux
   set LASTFM_API_KEY=your_key_here    # Windows (cmd)
   $env:LASTFM_API_KEY="your_key_here" # Windows (PowerShell)
5. Run
   `python media_aggregator.py --lastfm YOUR_LASTFM_USERNAME --letterboxd YOUR_LETTERBOXD_USERNAME

## Example
Input:
`
python media_aggregator.py --lastfm exampleuser --letterboxd exampleuser --trends
`

Output:

`
Last.fm: 1000 new tracks saved
Letterboxd: 48 new films saved

Items per month (last 12 months with data)
  2026-11  film   9
  2026-11  music  412
  2026-10  film   14
  2026-10  music  588

Top 5 artists
   143  Example Artist A
    97  Example Artist B
    81  Example Artist C
    64  Example Artist D
    52  Example Artist E

Average film rating by month
  2026-11  avg 3.94  (9 films)
  2026-10  avg 3.68  (14 films)
`

## Roadmap
- [] Expansion to more media types
- [] Advanced queries and trend data
- [] Schedule automatic API refreshes

## Author
Amarachi, github.com/okoama
