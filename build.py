#!/usr/bin/env python3
"""Build the three static language pages from content/*.json.

Usage:  python build.py
Output: index.html (FR), en/index.html (EN), ar/index.html (AR)
"""
from __future__ import annotations

import datetime as dt
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


ICON_PATHS = {
    "support": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
    "network": '<circle cx="12" cy="5" r="2.2"/><circle cx="5" cy="19" r="2.2"/><circle cx="19" cy="19" r="2.2"/><path d="M12 7.4V12M12 12l-5.5 5.4M12 12l5.5 5.4"/>',
    "system": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9l3 3-3 3M13 15h4"/>',
    "automation": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4"/><circle cx="12" cy="12" r="3.2"/><path d="M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
    "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>',
    "external": '<path d="M14 4h6v6M20 4l-9 9M10 6H6a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4"/>',
    "download": '<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>',
    "file": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9.5 12h5M9.5 16h5"/>',
    "arrow-up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 7l8.5 6 8.5-6"/>',
    "link": '<path d="M10 13a5 5 0 0 0 7.1 0l2-2a5 5 0 0 0-7.1-7.1l-1 1"/><path d="M14 11a5 5 0 0 0-7.1 0l-2 2a5 5 0 0 0 7.1 7.1l1-1"/>',
    "x": '<path d="M6 6l12 12M18 6L6 18"/>',
    "lock": '<rect x="5" y="10" width="14" height="10" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "shield": '<path d="M12 3l7 3v5c0 4.4-2.9 8.2-7 10-4.1-1.8-7-5.6-7-10V6l7-3z"/><path d="M9 12l2 2 4-4"/>',
}
THEME_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="8.2"/><path d="M12 3.8a8.2 8.2 0 0 0 0 16.4z" fill="currentColor" stroke="none"/></svg>'


def icon(name: str, cls: str = "icon") -> str:
    path = ICON_PATHS[name]
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{path}</svg>'


def load(lang: str) -> dict:
    core = json.loads((CONTENT / lang / "core.json").read_text(encoding="utf-8"))
    projects = json.loads((CONTENT / lang / "projects.json").read_text(encoding="utf-8"))
    core["projects"] = projects
    return core


def dots(kind: str = "window") -> str:
    if kind == "window":
        return '<span class="window-dots" aria-hidden="true"><i></i><i></i><i></i></span>'
    return '<span class="lang-dots" aria-hidden="true"></span>'


def prompt_line(command_html: str, cls: str = "prompt-line") -> str:
    return (
        f'<p class="{cls}" dir="ltr">'
        '<span class="prompt-user">anas@portfolio</span><span class="prompt-sep">:</span>'
        '<span class="prompt-path">~</span><span class="prompt-dollar">$</span>'
        f'<span class="prompt-cmd">{command_html}</span></p>'
    )


def doc_pair(view_cls: str, href: str, label: str, tag: str, dl_label: str) -> str:
    """A 'view' link (opens the PDF in a new tab) joined to a download-icon button for the same file."""
    tag_html = f'<span class="btn-tag">{esc(tag)}</span>' if tag else ""
    return (
        f'<span class="doc-pair">'
        f'<a class="btn {view_cls} doc-view" href="{href}" target="_blank" rel="noopener">'
        f'<span class="btn-icon">{icon("file")}</span><span>{esc(label)}</span>{tag_html}</a>'
        f'<a class="btn {view_cls} doc-dl" href="{href}" download aria-label="{esc(dl_label)}" title="{esc(dl_label)}">'
        f'<span class="btn-icon">{icon("download")}</span></a>'
        f'</span>'
    )


def header_html(code: str, d: dict, shared: dict, asset: str, langs: dict) -> str:
    ui = d["ui"]
    nav_items = [
        ("apropos", ui["nav"]["about"]),
        ("competences", ui["nav"]["skills"]),
        ("projets", ui["nav"]["projects"]),
        ("cours", ui["nav"]["courses"]),
        ("parcours", ui["nav"]["path"]),
        ("objectifs", ui["nav"]["goals"]),
        ("contact", ui["nav"]["contact"]),
    ]
    desk_nav = "".join(f'<li><a href="#{sid}" data-nav-link>{esc(label)}</a></li>' for sid, label in nav_items)
    mob_nav = "".join(f'<li><a href="#{sid}" data-mobile-link>{esc(label)}</a></li>' for sid, label in nav_items)
    lang_links = "".join(
        f'<a href="{asset}{esc(info["output"])}" hreflang="{lc}" lang="{lc}" title="{esc(info["lang_name"])}"'
        + (' aria-current="true"' if lc == code else "")
        + f'>{esc(info["lang_name"])}</a>'
        for lc, info in langs.items()
    )
    theme_options = (
        f'<option value="auto">{esc(ui["theme_auto"])}</option>'
        f'<option value="dark">{esc(ui["theme_dark"])}</option>'
        f'<option value="light">{esc(ui["theme_light"])}</option>'
    )
    logo = (
        f'<a class="logo" href="index.html" dir="ltr" aria-label="{esc(ui["brand_aria"])}">'
        '<span class="logo-mark" aria-hidden="true">&gt;_</span>'
        '<span class="logo-text">anas<span>@</span>portfolio<small>:~$</small></span></a>'
    )
    return f"""<a class="skip-link" href="#contenu">{esc(ui["skip"])}</a>
<header class="site-header" id="top">
  <div class="scroll-progress" aria-hidden="true"><span id="scroll-progress"></span></div>
  <div class="container header-inner">
    {logo}
    <nav class="main-nav" aria-label="{esc(ui["nav_label"])}"><ul>{desk_nav}</ul></nav>
    <div class="header-tools">
      <div class="lang-switch desktop-only" role="group" aria-label="{esc(ui["lang_label"])}">{lang_links}</div>
      <label class="theme-control">
        <span class="theme-icon" aria-hidden="true">{THEME_ICON}</span>
        <span class="sr">{esc(ui["theme_label"])}</span>
        <select data-theme-select aria-label="{esc(ui["theme_label"])}">{theme_options}</select>
      </label>
      <button class="terminal-trigger desktop-only" type="button" data-terminal-open aria-label="{esc(ui["terminal"])}" title="{esc(ui["terminal"])}"><span aria-hidden="true">&gt;_</span></button>
      <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-panel" aria-label="{esc(ui["open_menu"])}" data-label-open="{esc(ui["open_menu"])}" data-label-close="{esc(ui["close_menu"])}" data-menu-toggle>
        {icon("menu", "icon menu-icon")}
        {icon("x", "icon close-icon")}
      </button>
    </div>
  </div>
  <div class="mobile-panel" id="mobile-panel" data-mobile-panel>
    <nav aria-label="{esc(ui["mobile_nav_label"])}"><ul class="mobile-nav">{mob_nav}</ul></nav>
    <div class="mobile-panel-tools">
      <div class="lang-switch" role="group" aria-label="{esc(ui["lang_label"])}">{lang_links}</div>
      <button class="btn btn-ghost btn-sm" type="button" data-terminal-open><span class="term-glyph" aria-hidden="true">&gt;_</span>{esc(ui["terminal"])}</button>
    </div>
  </div>
</header>"""


def hero_html(d: dict, shared: dict, asset: str) -> str:
    h = d["hero"]
    ui = d["ui"]
    chips = "".join(
        f'<li class="chip{" chip--live" if i == 0 else ""}">{esc(c)}</li>' for i, c in enumerate(h["chips"])
    )
    steps = "".join(
        f'<li><span class="step-num" aria-hidden="true">{i + 1:02d}</span>'
        f'<div class="step-copy"><h3>{esc(s["title"])}</h3><p>{esc(s["text"])}</p></div></li>'
        for i, s in enumerate(h["steps"])
    )
    snapshot = "".join(
        f'<div class="snapshot-item"><strong>{esc(s["value"])}</strong><span>{esc(s["label"])}</span></div>'
        for s in h["snapshot"]
    )
    cv = f'{asset}{esc(shared["cv"])}'
    letter = f'{asset}{esc(shared["letter"])}'
    cv_pair = doc_pair("btn-primary", cv, h["cta_cv"], h["cv_note"], ui["dl_cv"])
    letter_pair = doc_pair("btn-ghost", letter, h["cta_letter"], "", ui["dl_letter"])
    return f"""<section class="hero" aria-label="{esc(ui["hero_label"])}">
  <div class="container hero-grid">
    <div class="hero-copy">
      {prompt_line(esc(h["prompt"]))}
      <h1 dir="auto">{d["name_html"]}</h1>
      <p class="role">{esc(h["role"])}</p>
      <p class="lead">{esc(h["lead"])}</p>
      <ul class="status-chips" aria-label="{esc(ui["hero_label"])}">{chips}</ul>
      <div class="actions hero-actions">
        {cv_pair}
        {letter_pair}
        <a class="btn btn-ghost" href="#contact"><span class="btn-icon">{icon("mail")}</span><span>{esc(h["cta_contact"])}</span></a>
        <button class="btn btn-ghost" type="button" data-terminal-open><span class="term-glyph" aria-hidden="true">&gt;_</span><span>{esc(h["cta_terminal"])}</span></button>
      </div>
    </div>
    <aside class="console" aria-label="{esc(ui["console_label"])}" data-console>
      <div class="panel-bar console-bar">
        {dots()}
        <span class="panel-title" dir="auto">{esc(h["console_title"])}</span>
        <span class="console-tag">{esc(h["console_tag"])}</span>
      </div>
      <ol class="steps" data-steps>{steps}</ol>
      <p class="console-foot"><span class="console-foot-prompt" aria-hidden="true">$</span><span>{esc(h["console_note"])}</span></p>
    </aside>
  </div>
  <div class="container">
    <div class="snapshot" aria-label="{esc(ui["snapshot_label"])}">{snapshot}</div>
  </div>
</section>"""


def section_head(d: dict, kicker: str, title: str, sid: str, intro: str = "") -> str:
    intro_html = f'<p class="section-intro">{esc(intro)}</p>' if intro else ""
    return (
        f'<header class="section-head" data-reveal><p class="kicker">{esc(kicker)}</p>'
        f'<h2 id="{sid}-title">{esc(title)}</h2>{intro_html}</header>'
    )


def about_html(d: dict) -> str:
    a = d["about"]
    paras = "".join(f"<p>{esc(p)}</p>" for p in a["paragraphs"])
    rows = "".join(f'<div class="profile-row"><dt>{esc(r["label"])}</dt><dd>{esc(r["value"])}</dd></div>' for r in a["profile"])
    head = section_head(d, a["kicker"], a["title"], "apropos")
    return f"""<section class="section" id="apropos" aria-labelledby="apropos-title">
  <div class="container section-grid">
    {head}
    <div class="section-body about-body">
      <div class="about-copy" data-reveal>{paras}</div>
      <div class="panel profile-panel" data-reveal>
        <div class="panel-bar">{dots()}<span class="panel-title" dir="ltr">{esc(a["panel_title"])}</span></div>
        <dl class="profile-list">{rows}</dl>
      </div>
    </div>
  </div>
</section>"""


def skills_html(d: dict) -> str:
    s = d["skills"]
    legend = "".join(f'<span class="{"legend-p" if i == 0 else "legend-n"}">{esc(v)}</span>' for i, v in enumerate(s["legend"]))
    cards = []
    for i, g in enumerate(s["groups"]):
        items = "".join(f'<li class="{esc(it["level"])}">{esc(it["name"])}</li>' for it in g["items"])
        cards.append(
            f'<article class="skill-card" data-reveal style="--delay:{i * 60}ms">'
            f'<div class="skill-head"><span class="skill-icon">{icon(g["icon"])}</span><h3>{esc(g["title"])}</h3></div>'
            f'<ul class="skill-list">{items}</ul></article>'
        )
    head = section_head(d, s["kicker"], s["title"], "competences", s.get("intro", ""))
    return f"""<section class="section" id="competences" aria-labelledby="competences-title">
  <div class="container section-grid">
    {head}
    <div class="section-body">
      <div class="legend" role="group" aria-label="{esc(d["ui"]["skills_legend_label"])}" data-reveal>{legend}</div>
      <div class="skill-grid">{"".join(cards)}</div>
    </div>
  </div>
</section>"""


def courses_html(d: dict) -> str:
    c = d["courses"]
    cards = []
    for i, g in enumerate(c["groups"]):
        modules = "".join(
            f'<div class="module"><dt>{esc(m["title"])}</dt><dd>{esc(m["text"])}</dd></div>'
            for m in g["modules"]
        )
        cards.append(
            f'<article class="course-card" data-reveal style="--delay:{i * 70}ms">'
            f'<div class="skill-head"><span class="skill-icon">{icon(g["icon"])}</span><h3>{esc(g["title"])}</h3></div>'
            f'<dl class="module-list">{modules}</dl></article>'
        )
    head = section_head(d, c["kicker"], c["title"], "cours", c.get("intro", ""))
    return f"""<section class="section" id="cours" aria-labelledby="cours-title">
  <div class="container section-grid">
    {head}
    <div class="section-body">
      <div class="course-grid">{"".join(cards)}</div>
    </div>
  </div>
</section>"""


def project_link(link: dict | None, external_icon: bool = True) -> str:
    if not link or not str(link.get("url", "")).strip():
        return "<!-- Lien à ajouter plus tard : renseigner link.url dans content/<langue>/projects.json puis relancer python build.py -->"
    url = esc(link["url"])
    is_http = str(link["url"]).startswith(("http://", "https://"))
    attrs = ' target="_blank" rel="noopener noreferrer"' if is_http else ""
    arrow = icon("external") if external_icon and is_http else icon("link")
    return f'<a class="project-link" href="{url}"{attrs}><span>{esc(link["label"])}</span>{arrow}</a>'


def projects_html(d: dict, shared: dict, asset: str, code: str) -> str:
    p = d["projects"]
    ui = d["ui"]
    order = shared["project_order"]
    incident = p["incident"]
    items_by_id = {it["id"]: it for it in p["items"]}
    filters = "".join(
        f'<button class="filter-btn" type="button" data-filter="{esc(f["id"])}" aria-pressed="{"true" if f["id"] == "all" else "false"}">{esc(f["label"])}</button>'
        for f in p["filters"]
    )
    rows = "".join(f"<div><dt>{esc(r['dt'])}</dt><dd>{esc(r['dd'])}</dd></div>" for r in incident["rows"])
    cards: list[str] = []
    for idx, pid in enumerate(order, start=1):
        if pid == "incident":
            cards.append(
                f'<article class="project-card project-card--featured" id="projet-{idx}" data-category="{esc(incident["category"])}" data-reveal>'
                f'<div class="ticket-bar"><span class="ticket-id">{esc(incident["ticket"])}</span>'
                f'<span class="ticket-status">{esc(incident["status"])}</span><span class="ticket-sep" aria-hidden="true"></span>'
                f'<span class="ticket-type">{esc(incident["type"])}</span></div>'
                f'<div class="project-body"><p class="project-cat">{esc(incident["category_label"])}</p>'
                f'<h3 class="project-title" tabindex="-1">{esc(incident["title"])}</h3>'
                f'<p class="project-summary">{esc(incident["summary"])}</p>'
                f'<details class="ticket-details"><summary>{esc(incident["details_label"])}</summary><dl>{rows}</dl></details>'
                f'{project_link(incident.get("link"))}</div></article>'
            )
            continue
        it = items_by_id[pid]
        img = it["image"]
        media = (
            f'<figure class="project-media"><div class="media-frame">'
            f'<img src="{asset}assets/img/{esc(img["file"])}" width="{img["width"]}" height="{img["height"]}" '
            f'loading="lazy" decoding="async" alt="{esc(img["alt"])}"></div>'
            f'<figcaption>{esc(img["caption"])}</figcaption></figure>'
        )
        pipeline = ""
        if it.get("pipeline"):
            steps = "".join(f"<li>{esc(x)}</li>" for x in it["pipeline"])
            pipeline = f'<ol class="pipeline">{steps}</ol>'
        tags = "".join(f"<li>{esc(t)}</li>" for t in it["tags"])
        cards.append(
            f'<article class="project-card" id="projet-{idx}" data-category="{esc(it["category"])}" data-reveal>'
            f'<div class="ticket-bar"><span class="ticket-id">{esc(it["ticket"])}</span><span class="ticket-sep" aria-hidden="true"></span>'
            f'<span class="ticket-type">{esc(it["type"])}</span></div>'
            f'{media}'
            f'<div class="project-body"><p class="project-cat">{esc(it["category_label"])}</p>'
            f'<h3 class="project-title" tabindex="-1">{esc(it["title"])}</h3>'
            f'<p class="project-summary">{esc(it["summary"])}</p>{pipeline}'
            f'<ul class="tag-list">{tags}</ul>{project_link(it.get("link"))}</div></article>'
        )
    head = section_head(d, p["kicker"], p["title"], "projets", p.get("intro", ""))
    return f"""<section class="section" id="projets" aria-labelledby="projets-title">
  <div class="container section-grid">
    {head}
    <div class="section-body">
      <div class="filter-bar" data-filters hidden>
        <div class="filters" role="group" aria-label="{esc(ui["filters_label"])}">{filters}</div>
        <p class="filter-count" id="project-count" role="status" aria-live="polite"></p>
      </div>
      <div class="projects-grid" data-projects>{"".join(cards)}</div>
    </div>
  </div>
</section>"""


def path_html(d: dict) -> str:
    p = d["path"]
    phases = []
    for phase in p["phases"]:
        items = []
        for it in phase["items"]:
            state = it.get("state", "done")
            state_class = {"current": " is-current", "future": " is-future"}.get(state, "")
            badge = ""
            if it.get("status"):
                badge_class = {"current": " badge--current", "future": " badge--future"}.get(state, " badge--done")
                badge = f'<span class="badge{badge_class}">{esc(it["status"])}</span>'
            text = f'<p>{esc(it["text"])}</p>' if it.get("text") else ""
            items.append(
                f'<li class="timeline-item{state_class}" data-reveal><div class="timeline-meta">'
                f'<span class="timeline-date" dir="auto">{esc(it["date"])}</span>{badge}</div>'
                f'<h3>{esc(it["title"])}</h3>{text}</li>'
            )
        phases.append(
            f'<div class="timeline-phase timeline-phase--{esc(phase["key"])}">'
            f'<h3 class="phase-label">{esc(phase["label"])}</h3>'
            f'<ol class="timeline">{"".join(items)}</ol></div>'
        )
    certs = []
    for c in p["certs"]:
        badge_class = " badge--current" if c.get("state", "current") == "current" else " badge--done"
        meta = f'<span class="cert-meta">{esc(c["meta"])}</span>' if c.get("meta") else ""
        progress = ""
        if c.get("progress"):
            pr = c["progress"]
            pct = round(pr["value"] / pr["max"] * 100, 1)
            progress = (
                f'<div class="progress" role="progressbar" aria-valuemin="0" aria-valuemax="{pr["max"]}" '
                f'aria-valuenow="{pr["value"]}" aria-label="{esc(c["title"])} — {esc(c.get("meta", ""))}">'
                f'<span style="width:{pct}%"></span></div>'
            )
        certs.append(
            f'<li><div class="cert-head"><span class="cert-title" dir="auto">{esc(c["title"])}</span>'
            f'<span class="badge{badge_class}">{esc(c["status"])}</span></div>{meta}{progress}</li>'
        )
    langs = "".join(
        f'<li><span class="lang-name">{esc(l["name"])}</span><span class="lang-right"><span class="lang-level">{esc(l["level"])}</span><span class="lang-code" dir="ltr">{esc(l["code"])}</span></span></li>'
        for l in p["langs"]
    )
    head = section_head(d, p["kicker"], p["title"], "parcours")
    return f"""<section class="section" id="parcours" aria-labelledby="parcours-title">
  <div class="container section-grid">
    {head}
    <div class="section-body">
      <div class="timeline-phases">{"".join(phases)}</div>
      <div class="path-grid">
        <section class="panel" aria-labelledby="certs-title" data-reveal>
          <h3 class="panel-heading" id="certs-title">{esc(p["certs_title"])}</h3>
          <ul class="cert-list">{"".join(certs)}</ul>
        </section>
        <section class="panel" aria-labelledby="langs-title" data-reveal style="--delay:80ms">
          <h3 class="panel-heading" id="langs-title">{esc(p["langs_title"])}</h3>
          <ul class="lang-list">{langs}</ul>
        </section>
      </div>
    </div>
  </div>
</section>"""


def goals_html(d: dict) -> str:
    g = d["goals"]
    swot = g["swot"]
    cards = []
    for grp in swot["groups"]:
        items = "".join(f"<li>{esc(x)}</li>" for x in grp["items"])
        cards.append(
            f'<article class="swot-card swot-card--{esc(grp["key"])}" data-code="{esc(grp.get("code", ""))}">'
            f'<div class="swot-head"><h4>{esc(grp["title"])}</h4><span class="swot-sub">{esc(grp["sub"])}</span></div>'
            f'<ul>{items}</ul></article>'
        )
    smart = g["smart"]
    rows = "".join(
        f'<div class="smart-row"><dt>{esc(r["label"])}</dt><dd>{esc(r["text"])}</dd></div>'
        for r in smart["rows"]
    )
    plan = g["plan"]
    steps = []
    for i, st in enumerate(plan["steps"], start=1):
        steps.append(
            f'<li class="plan-step">'
            f'<span class="plan-num" aria-hidden="true">{i:02d}</span>'
            f'<div class="plan-main"><h4>{esc(st["title"])}</h4><p>{esc(st["text"])}</p></div>'
            f'<div class="plan-meta plan-meta--when"><span class="plan-label">{esc(plan["when_label"])}</span>'
            f'<span class="plan-value">{esc(st["when"])}</span></div>'
            f'<div class="plan-meta plan-meta--result"><span class="plan-label">{esc(plan["result_label"])}</span>'
            f'<span class="plan-value">{esc(st["result"])}</span></div></li>'
        )
    head = section_head(d, g["kicker"], g["title"], "objectifs")
    return f"""<section class="section" id="objectifs" aria-labelledby="objectifs-title">
  <div class="container section-grid">
    {head}
    <div class="section-body goals-body">
      <div class="goal-block" data-reveal>
        <h3 class="goal-subtitle">{esc(swot["title"])}</h3>
        <p class="goal-intro">{esc(swot["intro"])}</p>
        <div class="swot-grid">{"".join(cards)}</div>
      </div>
      <div class="goal-block" data-reveal>
        <h3 class="goal-subtitle">{esc(smart["title"])}</h3>
        <p class="smart-statement">{esc(smart["statement"])}</p>
        <dl class="smart-list">{rows}</dl>
        <p class="smart-vision">{esc(smart["vision"])}</p>
      </div>
      <div class="goal-block" data-reveal>
        <h3 class="goal-subtitle">{esc(plan["title"])}</h3>
        <p class="goal-intro">{esc(plan["intro"])}</p>
        <ol class="plan-list">{"".join(steps)}</ol>
      </div>
    </div>
  </div>
</section>"""


def contact_html(d: dict, shared: dict, asset: str) -> str:
    c = d["contact"]
    email = shared["email"]
    ui = d["ui"]
    cv = f'{asset}{esc(shared["cv"])}'
    letter = f'{asset}{esc(shared["letter"])}'
    cv_pair = doc_pair("btn-ghost", cv, c["cv"], "", ui["dl_cv"])
    letter_pair = doc_pair("btn-ghost", letter, c["letter"], "", ui["dl_letter"])
    subject = c["prompt_subject"].replace('"', "")
    mail_cmd = f'mail -s &quot;{esc(subject)}&quot; {esc(email)}'
    head = section_head(d, c["kicker"], c["title"], "contact")
    return f"""<section class="section contact-section" id="contact" aria-labelledby="contact-title">
  <div class="container section-grid">
    {head}
    <div class="section-body">
      <div class="contact-panel" data-reveal>
        <div class="panel-bar">{dots()}<span class="panel-title" dir="ltr">{esc(c["panel_title"])}</span></div>
        <div class="contact-inner">
          {prompt_line(mail_cmd)}
          <h3 class="contact-title">{esc(c["headline"])}</h3>
          <p class="contact-lead">{esc(c["lead"])}</p>
          <p class="email-label">{esc(c["email_label"])}</p>
          <div class="email-row">
            <a class="email-link" href="mailto:{esc(email)}">{esc(email)}</a>
            <button class="copy-btn" type="button" data-copy="{esc(email)}" data-copied="{esc(c["copied"])}" data-copy-error="{esc(c["copy_error"])}" aria-label="{esc(c["copy"])} — {esc(email)}">{icon("copy")}<span data-copy-label>{esc(c["copy"])}</span></button>
          </div>
          <p class="contact-status">{esc(c["status"])}</p>
          <div class="actions contact-actions">
            <a class="btn btn-primary" href="{esc(shared["linkedin"])}" target="_blank" rel="noopener noreferrer"><span class="btn-icon">{icon("link")}</span><span>{esc(c["linkedin"])}</span><span class="btn-icon btn-icon-end">{icon("external")}</span></a>
            {cv_pair}
            {letter_pair}
            <button class="btn btn-ghost" type="button" data-terminal-open><span class="term-glyph" aria-hidden="true">&gt;_</span><span>{esc(c["terminal"])}</span></button>
          </div>
          <p class="sr" id="copy-status" role="status" aria-live="polite"></p>
        </div>
      </div>
    </div>
  </div>
</section>"""


def footer_html(code: str, d: dict, shared: dict, asset: str, langs: dict, year: int) -> str:
    f = d["footer"]
    ui = d["ui"]
    rights = {"fr": "Tous droits réservés.", "en": "All rights reserved.", "ar": "جميع الحقوق محفوظة."}[code]
    logo = (
        f'<a class="logo logo--footer" href="index.html" dir="ltr" aria-label="{esc(ui["brand_aria"])}">'
        '<span class="logo-mark" aria-hidden="true">&gt;_</span>'
        '<span class="logo-text">anas<span>@</span>portfolio</span></a>'
    )
    return f"""<footer class="site-footer">
  <div class="container footer-grid">
    <div class="footer-brand">
      {logo}
      <p class="footer-copy">© {year} {esc(shared["name"])} · {esc(f["location"])}. {esc(rights)}</p>
      <p class="footer-note">{esc(f["note"])}</p>
    </div>
    <div class="footer-settings">
      <label class="motion-control">
        <span class="motion-label">{esc(f["motion_label"])}</span>
        <select data-motion-select aria-label="{esc(f["motion_aria"])}">
          <option value="system">{esc(f["motion_system"])}</option>
          <option value="reduce">{esc(f["motion_reduce"])}</option>
        </select>
      </label>
    </div>
  </div>
</footer>
<button class="to-top" type="button" data-to-top aria-label="{esc(f["back_top"])}" title="{esc(f["back_top"])}">{icon("arrow-up")}</button>
<dialog class="terminal-modal" id="terminal" aria-labelledby="terminal-title" dir="ltr">
  <div class="terminal-shell">
    <div class="terminal-bar">{dots()}<span class="terminal-title" id="terminal-title">{esc(d["terminal"]["title"])}</span><button class="terminal-close" type="button" data-terminal-close aria-label="{esc(d["terminal"]["close"])}" title="{esc(d["terminal"]["close"])}">{icon("x")}</button></div>
    <div class="terminal-body">
      <div class="terminal-output" id="terminal-output" role="log" aria-live="polite" aria-relevant="additions"></div>
      <form class="terminal-form" id="terminal-form" autocomplete="off" novalidate>
        <label class="terminal-prompt" for="terminal-input" aria-hidden="true">anas@portfolio:~$</label>
        <input id="terminal-input" name="command" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="send" aria-label="{esc(d["terminal"]["input_label"])}">
      </form>
    </div>
  </div>
</dialog>"""


HEAD_SCRIPT = """<script>
(function () {
  var d = document.documentElement;
  try {
    d.classList.add('js');
    var pref = localStorage.getItem('anas-theme') || 'auto';
    var light = window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches;
    var theme = pref === 'auto' ? (light ? 'light' : 'dark') : pref;
    if (theme !== 'dark' && theme !== 'light') { theme = 'dark'; pref = 'auto'; }
    d.dataset.theme = theme;
    d.dataset.themePref = pref;
    d.style.colorScheme = theme;
    if (localStorage.getItem('anas-motion') === 'reduce') { d.dataset.motion = 'reduce'; }
  } catch (e) { d.dataset.theme = d.dataset.theme || 'dark'; }
})();
</script>"""


def build_page(code: str, core: dict, shared: dict, langs: dict, year: int) -> str:
    asset = "" if code == "fr" else "../"
    info = langs[code]
    ui = core["ui"]
    cv = f'{asset}{esc(shared["cv"])}'
    letter = f'{asset}{esc(shared["letter"])}'
    page = f"""<!DOCTYPE html>
<html lang="{code}" dir="{info["dir"]}" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(core["meta"]["title"])}</title>
<meta name="description" content="{esc(core["meta"]["description"])}">
<meta name="theme-color" content="{shared["theme_color_dark"]}">
<meta name="color-scheme" content="dark light">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Anas Ait Elasri">
<meta property="og:title" content="{esc(core["meta"]["title"])}">
<meta property="og:description" content="{esc(core["meta"]["description"])}">
<meta property="og:locale" content="{info["locale"].replace("_", "_")}">
<meta property="og:image" content="{asset}assets/img/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(core["meta"]["title"])}">
<meta name="twitter:description" content="{esc(core["meta"]["description"])}">
<meta name="twitter:image" content="{asset}assets/img/og-image.png">
<link rel="icon" href="{asset}assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{asset}assets/css/fonts.css">
<link rel="stylesheet" href="{asset}assets/css/style.css">
{HEAD_SCRIPT}
</head>
<body>
{header_html(code, core, shared, asset, langs)}
<main id="contenu">
{hero_html(core, shared, asset)}
{about_html(core)}
{skills_html(core)}
{projects_html(core, shared, asset, code)}
{courses_html(core)}
{path_html(core)}
{goals_html(core)}
{contact_html(core, shared, asset)}
</main>
{footer_html(code, core, shared, asset, langs, year)}
<script type="application/json" id="site-data">{json.dumps({
    "lang": code,
    "langPaths": {lc: asset + li["output"] for lc, li in langs.items()},
    "themeColors": {"dark": shared["theme_color_dark"], "light": shared["theme_color_light"]},
    "terminal": core["terminal"],
    "contactEmail": shared["email"],
    "cvUrl": cv,
    "letterUrl": letter,
    "projectCounts": {"many": ui["project_count"], "one": ui["project_count_one"]},
}, ensure_ascii=False).replace("</", "<\\/")}</script>
<script src="{asset}assets/js/main.js" defer></script>
</body>
</html>
"""
    return page


def main() -> None:
    shared = json.loads((CONTENT / "shared.json").read_text(encoding="utf-8"))
    langs = {l["code"]: l for l in shared["languages"]}
    year = dt.date.today().year
    for code, info in langs.items():
        core = load(code)
        out = ROOT / info["output"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_page(code, core, shared, langs, year), encoding="utf-8", newline="\n")
        print(f"built {info['output']} ({code}, {out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
