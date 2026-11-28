#!/usr/bin/env python3
"""Generate the Monitoring provision static site (plain HTML) into the repo root.

    python3 tools/build.py

Paths are prefixed with /monitoring so the site works as a GitHub project Pages site
at https://universalportal-amoeoo.github.io/monitoring/. Edit tools/sitedata.py for
the version label. No network access, no secrets.
"""
from __future__ import annotations
import html, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sitedata import *  # noqa

ROOT = Path(__file__).resolve().parent.parent
E = html.escape


def href(slug: str) -> str:
    return f"{BASE}/" if not slug else f"{BASE}/{slug}/"


def asset(path: str) -> str:
    return f"{BASE}/{path.lstrip('/')}"


GATE_HEAD = """<script>(function(){try{if(sessionStorage.getItem('up-gate')==='1')document.documentElement.classList.add('unlocked')}catch(e){}document.documentElement.classList.add('gate-on');})();</script>
<style>html.gate-on:not(.unlocked) body>*:not(#site-gate){display:none!important}html.gate-on:not(.unlocked) body{margin:0;background:#e8e8e8}html.unlocked #site-gate{display:none!important}</style>
"""
GATE_HTML = """<div id="site-gate" role="dialog" aria-labelledby="gate-title" aria-modal="true">
<div class="gate-card">
<div class="hd" id="gate-title">Sign in</div>
<div class="bd">
<p class="small">The login screen only hides pages in the browser; it is not real security.</p>
<form id="gate-form">
<label>Username <input type="text" name="user" autocomplete="username" required maxlength="80"></label>
<label>Password <input type="password" name="pass" autocomplete="current-password" required maxlength="200"></label>
<p id="gate-err" hidden>That username or password is not right.</p>
<div class="ft"><button type="submit" class="btn go" style="margin-left:0">Sign in</button></div>
</form>
</div>
</div>
</div>
"""


def head(title: str, desc: str, noindex: bool = False) -> str:
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · {SITE_NAME}</title>
<meta name="description" content="{E(desc)}">
{robots}<link rel="stylesheet" href="{asset('assets/style.css')}">
{GATE_HEAD}</head>
<body>
{GATE_HTML}"""


def nav_current(slug: str, cur: str) -> bool:
    if slug == cur:
        return True
    return bool(slug) and (cur == slug or cur.startswith(slug + "/"))


def page_titles(slug: str) -> tuple[str, str]:
    for s, m, t in list(PAGES) + list(SUBPAGES):
        if s == slug:
            return m, t
    raise KeyError(slug)


def topbar(cur: str) -> str:
    items = "".join(
        f'<li><a href="{href(s)}"{" aria-current=\"page\"" if nav_current(s, cur) else ""}>{E(t)}</a></li>'
        for s, t, _ in PAGES
    )
    items += f'<li><a href="{PORTAL_HOME}">Universal Portal</a></li>'
    items += '<li><a href="#gate-logout" id="gate-logout">Log out</a></li>'
    return f"""<header class="topbar"><div class="in">
<a class="brand" href="{href('')}">{SITE_NAME}</a><span class="testflag">DEMO</span>
<nav aria-label="Site"><ol class="site-menu">{items}</ol></nav>
</div></header>
<div class="uvbar">Unique visitors (this page): <span class="uv"><b class="uvc">…</b></span></div>"""


FOOT_NOTE = (
    "Monitoring provision is a static site. It stores no accounts, passwords, community strings "
    "or APIC credentials. Requests go by email and are approved by a person. Dummy examples use "
    "documentation IPv4 ranges (198.51.100.0/24, 203.0.113.0/24) and example.com addresses. "
    "Folder links end with <code>/</code>."
)


def foot(page_title: str) -> str:
    return f"""<footer>
<p class="meta">Page: <strong>{E(page_title)}</strong> · Version: <strong>{VERSION_LABEL}</strong></p>
<p class="meta">{FOOT_NOTE}</p>
</footer>
<script src="{asset('config.js')}"></script>
<script src="{asset('assets/gate.js')}"></script>
<script src="{asset('assets/sort.js')}"></script>
<script src="{asset('assets/site.js')}"></script>
</body>
</html>
"""


def menu(items: list[tuple[str, str]]) -> str:
    return '<ol class="page-menu" aria-label="On this page">' + "".join(
        f'<li><a href="#{i}">{E(t)}</a></li>' for i, t in items) + "</ol>"


def versions_section() -> str:
    return f"""<section class="card" id="versions">
<h2>Versions</h2>
<p>This is <strong>{VERSION_LABEL}</strong> (Melbourne time). Snapshots are under <a href="{href('history')}">history/</a>.</p>
</section>"""


COMMENTS = """<section class="card" id="comments">
<h2>Planning &amp; comments</h2>
<div id="comments-mount"></div>
</section>"""


def tbl(headers: list[str], rows: list[list[str]]) -> str:
    th = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tblwrap"><table class="sortable"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def page_shell(slug: str, intro: str, page_menu: list[tuple[str, str]], body: str, *, comments=True, versions=True) -> str:
    mt, title = page_titles(slug)
    ids = list(page_menu)
    if comments:
        ids.append(("comments", "Planning & comments"))
    if versions:
        ids.append(("versions", "Versions"))
    extra = (COMMENTS if comments else "") + (versions_section() if versions else "")
    return (head(title, intro[:150]) + topbar(slug)
            + f"""
<main>
<p class="kicker">{E(SITE_NAME)}</p>
<h1>{E(title)}</h1>
<p class="ver"><a href="{href('history')}">{VERSION_LABEL}</a></p>
<p class="lede">{intro}</p>
{menu(ids)}
{body}
{extra}
</main>
""" + foot(mt))


def home() -> str:
    intro = (
        "Request monitoring for an ACI tenant on AOAPIC (Cisco DevNet Always-On APIC 6.1(4h)): "
        "a tenant monitoring policy, SNMP trap destination, syslog destination and a health-score "
        "threshold. This is a static site. The form opens a prefilled email; nothing is applied to the APIC."
    )
    features = tbl(
        ["#", "Feature", "How it works", "Status", "Page"],
        [
            ["1", "New provision", "APIC-style dialog; Submit opens a prefilled email to the monitoring inbox", "Ready (email handler is a stub)", f'<a href="{href("provision")}">New provision</a>'],
            ["2", "Eligibility", "Registered Universal Portal account, privilege requester or higher, at least 1 token", "Described; live registry check is not wired yet", f'<a href="{href("how-it-works")}">How it works</a>'],
            ["3", "Approval", "Aung approves or denies by email (APPROVE / DENY). Only his registered approval address counts", "Ready (email)", f'<a href="{href("how-it-works")}">How it works</a>'],
            ["4", "Dry-run models", "After approval, Ansible (cisco.aci) models are generated with placeholder credentials", "Ready (not applied)", f'<a href="{href("how-it-works")}">How it works</a>'],
        ],
    )
    fields = tbl(
        ["Field", "Example (dummy)", "Notes"],
        [
            ["account", "UP-0001", "Dummy Universal Portal account ID"],
            ["tenant_name", "demo-tenant", "Dummy tenant name; not a live AOAPIC tenant list"],
            ["monitoring_policy", "mon-demo", "Dummy policy name"],
            ["snmp_trap_destination", "198.51.100.10", "Documentation range 198.51.100.0/24 (RFC 5737)"],
            ["snmp_community", "<code>{{ snmp_community }}</code>", "Placeholder only; never type a real community"],
            ["syslog_group", "slg-demo", "Dummy syslog destination group"],
            ["syslog_destination", "203.0.113.20", "Documentation range 203.0.113.0/24 (RFC 5737)"],
            ["syslog_severity", "warnings", "One of the APIC syslog severity values"],
            ["health_score_threshold", "70", "Dummy threshold (1–100)"],
            ["fault_notification_email", "ops@example.com", "Dummy example.com address"],
        ],
    )
    body = f"""
<section class="card" id="about"><h2>What this site is</h2>
<p>Monitoring provision sits next to <a href="{PORTAL_HOME}">Universal Portal</a>. A registered user with the <strong>requester</strong> privilege (or higher) and at least <strong>1 token</strong> can ask for monitoring objects on an ACI tenant in the shared Always-On sandbox. AOAPIC is Cisco’s shared simulator, so objects created there can be wiped or changed by other users.</p>
<p>This site does not talk to the APIC. Submit sends email only. After Aung approves, the operator kit builds a <strong>dry-run</strong> Ansible model. Nothing is applied.</p>
<div class="notice"><span class="test">DEMO / TEST MODE.</span> Example rows on this site are dummy data. Destinations use documentation IPv4 ranges only. Community strings and APIC passwords are placeholders such as <code>{{{{ snmp_community }}}}</code> and <code>{{{{ apic_password }}}}</code>.</div>
</section>
<section class="card" id="features"><h2>What you can do</h2>{features}</section>
<section class="card" id="example"><h2>Example values (dummy)</h2>
<p>These rows are samples for the form, not a live request and not a live inventory. Real request history is not collected on this site.</p>
{fields}</section>
<section class="card" id="start"><h2>Start here</h2>
<ol>
<li>Have an Active account on <a href="{PORTAL_HOME}">Universal Portal</a> with privilege requester or higher and at least 1 token.</li>
<li>Open <a href="{href('provision')}">New provision</a>, fill the dialog and press Submit. Your mail app opens a message to <code>{E(MONITORING_TO)}</code> with the subject <code>MONITORING &lt;UP-account-id&gt;</code>.</li>
<li>Aung reviews the request by email and replies APPROVE or DENY. You and he both get a status update. If approved, a dry-run model is produced; nothing is written to AOAPIC.</li>
</ol></section>
<section class="card" id="not-collected"><h2>Not collected</h2>
<ul>
<li><strong>Live request history:</strong> not collected. This site has no backend and does not list real requests.</li>
<li><strong>Giscus comments:</strong> not configured. The monitoring repo needs Discussions enabled and its ids set in <code>config.js</code>.</li>
<li><strong>Visitor counts:</strong> not collected. No collector is connected yet; GoatCounter needs a site code in <code>config.js</code>.</li>
<li><strong>Live tenant list or account registry:</strong> not collected on this site. Eligibility is checked later by the email flow once that hook is wired.</li>
</ul></section>
<section class="card" id="faq"><h2>FAQ</h2>
<p>The login screen only hides pages in the browser; it is not real security.</p>
</section>
"""
    return page_shell("", intro, [
        ("about", "What this site is"),
        ("features", "What you can do"),
        ("example", "Example values (dummy)"),
        ("start", "Start here"),
        ("not-collected", "Not collected"),
        ("faq", "FAQ"),
    ], body)



def provision_index() -> str:
    intro = (
        "This section lists provision tools on this site. Open a page below to start a request."
    )
    pages = tbl(
        ["Page", "What it is"],
        [[
            f'<a href="{href("provision/monitoring")}"><strong>Monitoring</strong></a>',
            "APIC-style dialog to request monitoring for an ACI tenant on AOAPIC: a tenant monitoring policy, SNMP trap destination, syslog destination and a health-score threshold. Submit opens a prefilled email to the monitoring inbox. Nothing is stored in the browser and nothing is applied to the APIC.",
        ]],
    )
    body = f"""
<section class="card" id="pages"><h2>Pages</h2>
<p>These are the pages under <code>/monitoring/provision/</code>. There are no other subpages in this folder yet.</p>
{pages}
</section>
"""
    return page_shell("provision", intro, [("pages", "Pages")], body)


def provision_form() -> str:

    intro = (
        "Fill this APIC-style dialog, then Submit. Nothing is stored in the browser: your mail app "
        "opens a prefilled message to the monitoring inbox. Do not type passwords, community strings "
        "or APIC credentials."
    )
    severities = ["alerts", "critical", "debugging", "emergencies", "error", "information", "notifications", "warnings"]
    opts = "".join(
        f'<option value="{s}"{" selected" if s == "warnings" else ""}>{s}</option>' for s in severities
    )
    form = f"""
<div class="dlg" role="group" aria-label="Create Monitoring provision">
<div class="hd"><span>Create Monitoring provision</span><span aria-hidden="true">×</span></div>
<form id="mon-form" novalidate><div class="bd">
<div class="row"><label for="f-account">Account ID<span class="req">required</span></label><div class="f"><input type="text" id="f-account" name="account" required maxlength="16" placeholder="UP-0001" autocomplete="off" pattern="[Uu][Pp]-\\d{{4}}"><div class="hint">Your Universal Portal account ID, as given in the approval email (UP-0000 format).</div></div></div>
<div class="row"><label for="f-tenant">Tenant name<span class="req">required</span></label><div class="f"><input type="text" id="f-tenant" name="tenant_name" required maxlength="64" placeholder="demo-tenant" pattern="[A-Za-z0-9_.:-]+" autocomplete="off"><div class="hint">ACI name: letters, numbers, underscore, dot, colon or hyphen. System tenants (common, infra, mgmt) are not allowed.</div></div></div>
<div class="row"><label for="f-policy">Monitoring policy<span class="req">required</span></label><div class="f"><input type="text" id="f-policy" name="monitoring_policy" required maxlength="64" placeholder="mon-demo" pattern="[A-Za-z0-9_.:-]+" autocomplete="off"><div class="hint">Tenant monitoring policy name (mon:EPGPol).</div></div></div>
<div class="row"><label for="f-trap">SNMP trap destination<span class="req">required</span></label><div class="f"><input type="text" id="f-trap" name="snmp_trap_destination" required maxlength="15" placeholder="198.51.100.10" inputmode="decimal" autocomplete="off"><div class="hint">IPv4 in 198.51.100.0/24 or 203.0.113.0/24 only (documentation ranges). Dummy example: 198.51.100.10.</div></div></div>
<div class="row"><label for="f-comm">SNMP community</label><div class="f"><input type="text" id="f-comm" name="snmp_community" value="{{{{ snmp_community }}}}" readonly><div class="hint">Placeholder only. A real community string is never accepted; the model uses <code>{{{{ snmp_community }}}}</code>.</div></div></div>
<div class="row"><label for="f-slg">Syslog destination group<span class="req">required</span></label><div class="f"><input type="text" id="f-slg" name="syslog_group" required maxlength="64" placeholder="slg-demo" pattern="[A-Za-z0-9_.:-]+" autocomplete="off"></div></div>
<div class="row"><label for="f-slog">Syslog destination<span class="req">required</span></label><div class="f"><input type="text" id="f-slog" name="syslog_destination" required maxlength="15" placeholder="203.0.113.20" inputmode="decimal" autocomplete="off"><div class="hint">IPv4 in 198.51.100.0/24 or 203.0.113.0/24 only. Dummy example: 203.0.113.20.</div></div></div>
<div class="row"><label for="f-sev">Syslog severity<span class="req">required</span></label><div class="f"><select id="f-sev" name="syslog_severity" required>{opts}</select></div></div>
<div class="row"><label for="f-hs">Health-score threshold<span class="req">required</span></label><div class="f"><input type="number" id="f-hs" name="health_score_threshold" required min="1" max="100" value="70"><div class="hint">Integer from 1 to 100. Recorded on the request; there is no cisco.aci module applied for this field.</div></div></div>
<div class="row"><label for="f-fault">Fault notification email<span class="req">required</span></label><div class="f"><input type="email" id="f-fault" name="fault_notification_email" required maxlength="120" placeholder="ops@example.com" autocomplete="off"><div class="hint">Where fault notices should be sent. Dummy example: ops@example.com. Recorded on the request; not applied to the APIC.</div></div></div>
</div><div class="ft"><button class="btn alt" type="reset">Cancel</button><button class="btn go" type="submit">Submit</button></div></form></div>
<div id="mon-warn" class="notice warn" hidden></div>
<div id="mon-out" hidden><div class="notice info">Your email app should open with the message filled in. If it did not, copy the text below into a new email to <code>{E(MONITORING_TO)}</code> with the subject <code>MONITORING &lt;UP-account-id&gt;</code>, or use <a id="mon-mail" href="mailto:{E(MONITORING_TO)}?subject=MONITORING">this link</a>.</div>
<textarea id="mon-text" rows="16" readonly style="width:100%;font:12px Consolas,monospace"></textarea></div>
<noscript><div class="notice warn">JavaScript is off. Email <code>{E(MONITORING_TO)}</code> with subject <code>MONITORING &lt;UP-account-id&gt;</code> and key: value lines for account, tenant_name, monitoring_policy, snmp_trap_destination, snmp_community (<code>{{{{ snmp_community }}}}</code> only), syslog_group, syslog_destination, syslog_severity, health_score_threshold and fault_notification_email.</div></noscript>
"""
    body = f"""
<section class="card" id="form"><h2>Create Monitoring provision</h2>
{form}
</section>
<section class="card" id="what-happens"><h2>What happens next</h2>
<ol>
<li>The monitoring inbox receives your <code>MONITORING &lt;UP-account-id&gt;</code> email and parses the key: value body into a request record.</li>
<li>The flow is meant to confirm you are Active, have privilege requester or higher, and have at least 1 token. That live registry check is not wired yet.</li>
<li>Aung gets an approval email. Only a reply from his registered approval address, with <code>APPROVE</code> or <code>DENY</code>, counts. The same words from anyone else are ignored.</li>
<li>If approved, a dry-run Ansible (cisco.aci) model is generated with placeholder credentials. Nothing is applied to AOAPIC.</li>
</ol>
<p class="small">Typical timing is not collected: approval depends on when Aung reads the email.</p>
</section>
<section class="card" id="data"><h2>What you share</h2>
<p>The tenant name, policy names, documentation-range destinations, a health-score threshold and a notification email, sent from your registered address. Please never include passwords, community strings or APIC credentials. The community field is locked to the placeholder <code>{{{{ snmp_community }}}}</code>.</p>
</section>
"""
    return page_shell("provision/monitoring", intro, [
        ("form", "Create Monitoring provision"),
        ("what-happens", "What happens next"),
        ("data", "What you share"),
    ], body)


def how() -> str:
    intro = (
        "From a registered Universal Portal account to a dry-run monitoring model: one request, "
        "one approval by Aung, and nothing applied to AOAPIC."
    )
    svg = f'''<figure><svg viewBox="0 0 960 250" role="img" aria-label="Six step flow from eligibility to a dry-run model" xmlns="http://www.w3.org/2000/svg" font-family="Arial,sans-serif" font-size="14"><defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8z" fill="#4a4a4a"/></marker></defs>
<rect x="20" y="40" width="190" height="70" fill="#e2e2e2" stroke="#9a9a9a"/><text x="115" y="70" text-anchor="middle" fill="#3f3f3f">1 Portal account</text><text x="115" y="90" text-anchor="middle" fill="#6b6b6b" font-size="11">requester+ · ≥1 token</text>
<line x1="210" y1="75" x2="253" y2="75" stroke="#4a4a4a" stroke-width="2" marker-end="url(#a)"/>
<rect x="255" y="40" width="190" height="70" fill="#e9f6f8" stroke="#9a9a9a"/><text x="350" y="70" text-anchor="middle" fill="#3f3f3f">2 New provision</text><text x="350" y="90" text-anchor="middle" fill="#6b6b6b" font-size="11">mailto MONITORING</text>
<line x1="445" y1="75" x2="488" y2="75" stroke="#4a4a4a" stroke-width="2" marker-end="url(#a)"/>
<rect x="490" y="40" width="190" height="70" fill="#e9f6f8" stroke="#9a9a9a"/><text x="585" y="70" text-anchor="middle" fill="#3f3f3f">3 Parse request</text><text x="585" y="90" text-anchor="middle" fill="#6b6b6b" font-size="11">key: value body</text>
<line x1="680" y1="75" x2="723" y2="75" stroke="#4a4a4a" stroke-width="2" marker-end="url(#a)"/>
<rect x="725" y="40" width="190" height="70" fill="#e9f6f8" stroke="#9a9a9a"/><text x="820" y="70" text-anchor="middle" fill="#3f3f3f">4 Aung approves</text><text x="820" y="90" text-anchor="middle" fill="#6b6b6b" font-size="11">APPROVE or DENY</text>
<line x1="820" y1="110" x2="820" y2="138" stroke="#4a4a4a" stroke-width="2" marker-end="url(#a)"/>
<rect x="585" y="145" width="190" height="62" fill="#e2e2e2" stroke="#9a9a9a"/><text x="680" y="182" text-anchor="middle" fill="#3f3f3f">5 Dry-run models</text>
<line x1="585" y1="176" x2="543" y2="176" stroke="#4a4a4a" stroke-width="2" marker-end="url(#a)"/>
<rect x="350" y="145" width="190" height="62" fill="#e2e2e2" stroke="#9a9a9a"/><text x="445" y="174" text-anchor="middle" fill="#3f3f3f">6 Not applied</text><text x="445" y="192" text-anchor="middle" fill="#6b6b6b" font-size="11">nothing written to AOAPIC</text>
<text x="20" y="235" fill="#6b6b6b" font-size="12">Teal boxes = the monitoring email flow. Step 4 is a decision only Aung can make, from his registered approval address.</text>
</svg><figcaption>Original schematic.</figcaption></figure>'''
    steps = tbl(
        ["#", "Step", "Who", "Channel", "Result"],
        [
            ["1", "Be eligible", "You", f'Registered on <a href="{PORTAL_HOME}">Universal Portal</a>: Active, privilege requester or higher, at least 1 token', "Account ready to request"],
            ["2", "Submit a request", "You", f'Form on this site opens email to <code>{E(MONITORING_TO)}</code>, subject <code>MONITORING &lt;UP-account-id&gt;</code>, key: value body', "Request arrives in the inbox"],
            ["3", "Parse and record", "Operator kit", "parse_monitoring.py reads the email; no APIC call", "Request record; invalid destinations or real community strings are rejected"],
            ["4", "Approve or deny", "Aung", "Email <code>APPROVE</code> or <code>DENY</code> from his registered approval address only", "Decision recorded; any other sender is ignored"],
            ["5", "Dry-run models", "Operator kit", "Ansible (cisco.aci) playbook with <code>{{ apic_host }}</code>, <code>{{ apic_username }}</code>, <code>{{ apic_password }}</code>, <code>{{ snmp_community }}</code>", "Model files only"],
            ["6", "Apply step", "Nobody (this flow)", "Not switched on", "Nothing is written to AOAPIC"],
        ],
    )
    body = f"""
<section class="card" id="flow"><h2>Flow diagram</h2>{svg}</section>
<section class="card" id="steps"><h2>Step by step</h2>{steps}</section>
<section class="card" id="rules"><h2>Rules the flow enforces</h2>
<ul>
<li>Only a Universal Portal account that is <strong>Active</strong>, has the <strong>requester</strong> privilege or higher (requester, approver, admin) and has at least 1 token is meant to open a request. The live registry check is not wired yet.</li>
<li>SNMP and syslog destinations must be in the documentation ranges <code>198.51.100.0/24</code> or <code>203.0.113.0/24</code>. Private lab addresses are rejected.</li>
<li>The SNMP community in the request must be the placeholder <code>{{{{ snmp_community }}}}</code>. Real community strings are rejected.</li>
<li>Only Aung’s approval, sent from his registered approval address, counts. The same words from anyone else are ignored and flagged.</li>
<li>Nothing is applied to the APIC. AOAPIC is a shared sandbox that may be wiped. Approved requests stop at a dry-run model.</li>
</ul></section>
"""
    return page_shell("how-it-works", intro, [
        ("flow", "Flow diagram"),
        ("steps", "Step by step"),
        ("rules", "Rules the flow enforces"),
    ], body)


def history_index() -> str:
    rows = []
    for ver, when, change in HISTORY:
        label = f"<strong>{ver}</strong> (current)" if ver == VERSION else ver
        rows.append([
            label,
            when,
            change,
            f'<a href="{href("history")}{ver}/">history/{ver}/</a>',
        ])
    t = tbl(
        ["Version", "Date (Melbourne)", "Change", "Snapshot"],
        rows,
    )
    return (head("History", "Version history") + topbar("history") + f"""
<main><p class="kicker">{E(SITE_NAME)}</p><h1>History</h1>
<p class="ver">{VERSION_LABEL}</p>
ol_PLACEHOLDER
<section class="card" id="versions"><h2>Versions</h2>{t}</section>
</main>""".replace("ol_PLACEHOLDER", menu([("versions", "Versions")])) + foot("History"))


def write_page(slug: str, content: str, root: Path | None = None) -> None:
    dest = (root or ROOT)
    d = dest / slug if slug else dest
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(content, encoding="utf-8")


def main() -> None:
    out = {
        "": home(),
        "provision": provision_index(),
        "provision/monitoring": provision_form(),
        "how-it-works": how(),
    }
    for slug, content in out.items():
        write_page(slug, content)
    (ROOT / "history").mkdir(exist_ok=True)
    (ROOT / "history" / "index.html").write_text(history_index(), encoding="utf-8")
    # Write a snapshot for the current version only. Never overwrite older folders such as history/v1 or history/v2.
    snap = ROOT / "history" / VERSION
    write_page("", out[""], snap)
    write_page("provision", out["provision"], snap)
    write_page("provision/monitoring", out["provision/monitoring"], snap)
    nf = head("Not found", "Page not found", True) + topbar("") + f'<main><h1>Page not found</h1><p>Try the <a href="{href("")}">home page</a>.</p></main>' + foot("Not found")
    (ROOT / "404.html").write_text(nf, encoding="utf-8")
    (ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    print("built", len(out) + 3, "pages")


if __name__ == "__main__":
    main()
