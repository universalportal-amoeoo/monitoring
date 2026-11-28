"""Shared constants for the Monitoring provision static site generator."""
VERSION = "v3"
VERSION_DATE = "28 Nov 2026, 10:28 PM AEDT"
VERSION_LABEL = f"{VERSION} · {VERSION_DATE}"

SITE_NAME = "Monitoring provision"
BASE = "/monitoring"
MONITORING_TO = "calamaro+monitoring@mail.grokbot.com"
PORTAL_HOME = "/"

# Pages on this site: slug -> (menu title, h1)
PAGES = [
    ("", "Home", "Monitoring provision"),
    ("provision", "New provision", "New provision"),
    ("how-it-works", "How it works", "How it works"),
    ("history", "History", "History"),
]

# Generated pages that are not top-nav items: slug -> (footer/menu title, h1)
SUBPAGES = [
    ("provision/monitoring", "New provision", "New monitoring provision"),
]

# Frozen and current versions for the History table. Do not rewrite older snapshot folders.
# Newest first, matching the v2 history table order.
HISTORY = [
    (
        "v3",
        VERSION_DATE,
        "Move the New provision form to provision/monitoring/. Add a provision index at provision/ that links to the Monitoring form. No redirects; existing /monitoring/provision/ links now land on the index.",
    ),
    (
        "v2",
        "28 Nov 2026, 10:21 PM AEDT",
        "Client-side login gate on every page (including history snapshots and 404). A Log out link is in the menu. The login screen only hides pages in the browser; it is not real security.",
    ),
    (
        "v1",
        "28 Nov 2026, 8:56 PM AEDT",
        "First build: Home, New provision (APIC-style mailto form at provision/), How it works, History. Dummy data only. Dry-run Ansible after email approval; nothing applied to AOAPIC.",
    ),
]
