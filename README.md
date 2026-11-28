# Monitoring provision (static site)

Target: https://universalportal-amoeoo.github.io/monitoring/ — repo `universalportal-amoeoo/monitoring` (branch `main`, GitHub Pages from root, project site under `/monitoring/`).

Status: built locally, **not pushed** (the GitHub organisation `universalportal-amoeoo` must be created by Aung first).

Purpose: request monitoring objects for an ACI tenant on AOAPIC (Cisco DevNet Always-On APIC 6.1(4h)): a tenant monitoring policy, SNMP trap destination, syslog destination group and a health-score threshold. It is a static site, so everything that needs a record happens by email to `calamaro+monitoring@mail.grokbot.com` and is approved by Aung. After approval the operator kit (`aoapic-new-tenant/monitoring/parse_monitoring.py`) builds a **dry-run** Ansible (cisco.aci) model. Nothing is applied to the APIC.

Eligible requesters are registered Universal Portal users with privilege **requester** or higher and at least **1 token**. The live registry check is not wired yet.

## Layout
```
index.html                     Home
provision/                     Section index (lists subpages)
provision/monitoring/          New provision form (APIC-style dialog, mailto MONITORING <UP-account-id>)
how-it-works/                  Flow, rules, dry-run only
history/                       Version table; history/v1/ and history/v2/ are frozen; history/v3/ snapshots Home, the provision index and the form
config.js                      public config: mailbox, Giscus ids, GoatCounter code, client-side gate hash (all optional, no secrets)
assets/                        style.css, sort.js (table sorting), site.js, gate.js
tools/                         build.py, linkcheck.py, shots.py
data/visitors.json             empty visitor data ("not collected")
```

Asset and page links use the `/monitoring/` prefix so they resolve on GitHub project Pages. The numbered menu also links to Universal Portal home (`/`).

Regenerate pages: `python3 tools/build.py` (edit the version label in `tools/sitedata.py`).
Check: `python3 tools/linkcheck.py`.
Preview: place this repo at `/monitoring/` under a local web root (for example a parent folder that also holds Universal Portal at `/`) and run `python3 -m http.server` from that parent. Then `python3 tools/shots.py http://localhost:<port>/monitoring`.

## Dummy data and ranges
Examples on the site use documentation IPv4 ranges only (`198.51.100.0/24`, `203.0.113.0/24`) and `example.com` addresses. The SNMP community is always the placeholder `{{ snmp_community }}`. No private lab addresses, organisation names or credentials appear here.

## To switch on (Aung)
1. Create the free GitHub org `universalportal-amoeoo`, then the repo `monitoring`, push, Settings > Pages > main / root (the site is served at `/monitoring/`).
2. Giscus: enable Discussions on the repo, run giscus.app, fill `giscus` in `config.js` (comments show "not configured" until then).
3. Optional GoatCounter: create a site, put its code in `config.js` `goatcounter`.
4. Wire the live Universal Portal registry check (Active, requester+, at least 1 token) into the email flow.

The site is public and indexable: it contains no personal data and only dummy example rows.
