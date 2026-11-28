"""Shared constants for the Monitoring provision static site generator."""
VERSION = "v2"
VERSION_DATE = "28 Nov 2026, 10:21 PM AEDT"
VERSION_LABEL = f"{VERSION} · {VERSION_DATE}"

SITE_NAME = "Monitoring provision"
BASE = "/monitoring"
MONITORING_TO = "calamaro+monitoring@mail.grokbot.com"
PORTAL_HOME = "/"

# Pages on this site: slug -> (menu title, h1)
PAGES = [
    ("", "Home", "Monitoring provision"),
    ("provision", "New provision", "New monitoring provision"),
    ("how-it-works", "How it works", "How it works"),
    ("history", "History", "History"),
]
