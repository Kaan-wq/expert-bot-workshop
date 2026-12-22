"""
Nice ways to look at results: a trip card, two trips side by side, and the badge.
They only draw things: if a crew's answer doesn't follow the expected format,
they show the text as it is instead of failing.
"""
import difflib
import html
import re
from datetime import date

from .i18n import t
from .ready_made import find_total

INK, PAPER, NIGHT, AMBER, GREEN, RED = "#14181F", "#FBF9F4", "#2B2D42", "#E9A23B", "#3E8E5A", "#C2552E"
FONT = "font-family:Inter,Helvetica,Arial,sans-serif"


def _text(x):
    """Accept a string, a CrewAI result, a task (its output) or None."""
    if x is None:
        return ""
    if isinstance(x, str):
        return x
    out = getattr(x, "output", None)  # a Task after a run
    if out is not None and getattr(out, "raw", None) is not None:
        return out.raw
    return str(getattr(x, "raw", x))


def _show(markup):
    from IPython.display import HTML, display

    display(HTML(markup))


def _clean(line):
    line = re.sub(r"[*_`#>]+", "", line).strip()
    return re.sub(r"^[-•·\d.)\s]+", "", line).strip()


# ---------------------------------------------------------------------------
# Trip card
# ---------------------------------------------------------------------------
def _days(plan):
    """Split a plan into [(day title, [lines])] using 'Day 1', 'Day 2'... headings."""
    parts = re.split(r"(?im)^[^\S\n]*[#*\-\s]*((?:day|jour)\s*\d+[^\n]*)$", plan)
    days = []
    for i in range(1, len(parts) - 1, 2):
        title = _clean(parts[i]).rstrip(":")
        lines = [_clean(l) for l in parts[i + 1].splitlines()]
        lines = [l for l in lines if len(l) > 2]
        if lines:
            days.append((title, lines))
    return days


def _item(line):
    when = ""
    m = re.match(r"(?i)^(morning|afternoon|evening|night|lunch|dinner|breakfast|matin|après-midi|apres-midi|soir|soirée|nuit|midi|déjeuner|dîner|petit-déjeuner|\d{1,2}[:h]\d{0,2}\s*(?:am|pm)?)\b\s*[:\-–]?\s*", line)
    if m:
        when, line = m.group(1).strip().capitalize(), line[m.end():]
    price = re.search(r"(\d+(?:[.,]\d+)?)\s*€|€\s*(\d+(?:[.,]\d+)?)|(\bfree\b|\bgratuit\b)", line, re.I)
    tag = ""
    if price:
        tag = t("free", "gratuit") if price.group(3) else f"{(price.group(1) or price.group(2))} €"
        line = (line[:price.start()] + line[price.end():])          # the price goes in the chip
        line = re.sub(r"\(\s*\)|[,;:\-–(]\s*$", "", line.strip()).strip()
    return when, line.strip(" :-–,"), tag


def show_trip_card(plan, budget_text=None, destination="", max_budget=None, title=None):
    """Draw the plan as a trip card: one column per day, and the budget as a gauge."""
    plan_text, budget_str = _text(plan), _text(budget_text)
    total = find_total(budget_str) or find_total(plan_text)
    days = _days(plan_text)
    head = html.escape(title or ((t("Weekend in ", "Week-end à ") + destination) if destination else t("Your trip", "Ton voyage")))

    gauge = ""
    if total is not None and max_budget:
        pct = min(100, round(100 * total / max_budget))
        ok = total <= max_budget
        gauge = f"""<div style="margin-top:12px">
          <div style="display:flex;justify-content:space-between;font-size:14px;color:#C9CCDA">
            <span>{t("Budget per person", "Budget par personne")}</span><b style="color:{'#9BD18B' if ok else '#F4A38A'}">{total:g} € / {max_budget:g} €
            {t('✓ within budget', '✓ budget respecté') if ok else t('✗ over budget', '✗ budget dépassé')}</b></div>
          <div style="height:12px;background:#3D405B;border-radius:6px;margin-top:6px;overflow:hidden">
            <div style="width:{pct}%;height:100%;background:{GREEN if ok else RED}"></div></div></div>"""
    elif total is not None:
        gauge = f'<div style="margin-top:10px;color:#C9CCDA">{t("Total per person", "Total par personne")} : <b style="color:{PAPER}">{total:g} €</b></div>'

    if days:
        cols = []
        for title_, lines in days:
            rows = []
            for line in lines[:10]:
                when, what, tag = _item(line)
                rows.append(f"""<div style="display:flex;gap:10px;align-items:flex-start;padding:8px 0;border-top:1px solid #E6E0D4">
                  <span style="min-width:74px;font-size:12px;font-weight:700;color:{AMBER}">{html.escape(when)}</span>
                  <span style="flex:1;font-size:14px;line-height:1.4;color:{INK}">{html.escape(what)}</span>
                  {f'<span style="white-space:nowrap;font-size:12px;font-weight:700;background:#F2EAD6;border-radius:10px;padding:2px 8px;color:{INK}">{html.escape(tag)}</span>' if tag else ''}
                </div>""")
            cols.append(f"""<div style="flex:1;min-width:240px;background:{PAPER};border-radius:12px;padding:12px 14px">
              <div style="font-weight:800;font-size:16px;color:{INK};margin-bottom:4px">📅 {html.escape(title_)}</div>{''.join(rows)}</div>""")
        body = f'<div style="display:flex;gap:12px;flex-wrap:wrap;padding:14px;background:#EDE7DA">{"".join(cols)}</div>'
    else:
        body = f'<div style="padding:16px;background:{PAPER};white-space:pre-wrap;font-size:14px;color:{INK}">{html.escape(plan_text)}</div>'

    _show(f"""<div style="{FONT};max-width:900px;border-radius:14px;overflow:hidden;border:1px solid #D8D1C3;margin:8px 0">
      <div style="background:{NIGHT};padding:16px 18px;color:{PAPER}">
        <div style="font-size:22px;font-weight:800">🧳 {head}</div>
        <div style="font-size:14px;color:#C9CCDA">{t("4 friends · 2 days · planned by your AI crew", "4 amis · 2 jours · organisé par ton équipe d'IA")}</div>{gauge}
      </div>{body}</div>""")


# ---------------------------------------------------------------------------
# Two trips side by side
# ---------------------------------------------------------------------------
def compare_trips(trip_1, trip_2, lessons=None):
    """Show two plans side by side: what disappeared in red, what's new in green."""
    a = [l for l in (_clean(x) for x in _text(trip_1).splitlines()) if l]
    b = [l for l in (_clean(x) for x in _text(trip_2).splitlines()) if l]
    left, right = [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        for line in a[i1:i2]:
            style = "" if op == "equal" else f"background:#FBE3DC;text-decoration:line-through;text-decoration-color:{RED}"
            left.append(f'<div style="padding:4px 8px;border-radius:6px;{style}">{html.escape(line)}</div>')
        for line in b[j1:j2]:
            style = "" if op == "equal" else "background:#DDF0E2"
            right.append(f'<div style="padding:4px 8px;border-radius:6px;{style}">{"✚ " if op != "equal" else ""}{html.escape(line)}</div>')
    same = a == b and a
    lesson_box = ""
    if lessons:
        items = "".join(f"<li>{html.escape(l.lstrip('- ').strip())}</li>" for l in str(lessons).splitlines() if l.strip())
        lesson_box = f"""<div style="background:#EDE7F6;border-left:5px solid #7B5EA7;padding:10px 14px;margin-bottom:10px;border-radius:0 10px 10px 0">
          <b>📓 {t("What the crew remembered", "Ce dont l'équipe se souvient")}</b><ul style="margin:6px 0 0 18px;padding:0">{items}</ul></div>"""
    col = 'flex:1;min-width:260px;background:#FBF9F4;border:1px solid #D8D1C3;border-radius:12px;padding:12px;font-size:14px;line-height:1.45'
    _show(f"""<div style="{FONT};max-width:960px;color:{INK}">{lesson_box}
      <div style="display:flex;gap:12px;flex-wrap:wrap">
        <div style="{col}"><div style="font-weight:800;margin-bottom:6px">{t("Trip 1 · no memory", "Voyage 1 · sans mémoire")}</div>{''.join(left) or t('(empty)', '(vide)')}</div>
        <div style="{col}"><div style="font-weight:800;margin-bottom:6px">{t("Trip 2 · with memory", "Voyage 2 · avec mémoire")}</div>{''.join(right) or t('(empty)', '(vide)')}</div>
      </div>
      <div style="font-size:13px;color:#4A5361;margin-top:6px">{t("🤔 The two trips are identical: the crew didn't change anything. Try clearer feedback, then run the coach and trip 2 again.", "🤔 Les deux voyages sont identiques : l'équipe n'a rien changé. Donne un retour plus clair, puis relance le coach et le voyage 2.") if same else t("Red = gone in trip 2 · Green = new in trip 2", "Rouge = disparu dans le voyage 2 · Vert = nouveau dans le voyage 2")}</div></div>""")


# ---------------------------------------------------------------------------
# The badge
# ---------------------------------------------------------------------------
IDEAS = [
    ("🎭", "Role-play", "gave agents a real identity"),
    ("🎯", "Focus", "one specialist per job"),
    ("🤝", "Cooperation", "context, a critic, delegation"),
    ("🔧", "Tools", "web search + a homemade calculator"),
    ("🛡️", "Guardrails", "checked work before trusting it"),
    ("🧠", "Memory", "a crew that learns"),
]


IDEAS_FR = [
    ("🎭", "Jeu de rôle", "a donné une vraie identité aux agents"),
    ("🎯", "Spécialisation", "un spécialiste par tâche"),
    ("🤝", "Coopération", "contexte, critique, délégation"),
    ("🔧", "Outils", "recherche web + une calculatrice maison"),
    ("🛡️", "Garde-fous", "vérifier le travail avant d'y croire"),
    ("🧠", "Mémoire", "une équipe qui apprend"),
]


def show_badge(name, boss_mission=None):
    """Your certificate: the six big ideas of agentic AI, mastered."""
    name = (name or "").strip()
    if not name or name == "...":
        print(t("✋ Write your name first (replace the ... with it).", "✋ Écris d'abord ton prénom (remplace les ...)."))
        return
    ideas = IDEAS_FR if t("en", "fr") == "fr" else IDEAS
    tiles = "".join(f"""<div style="background:#3D405B;border-radius:10px;padding:10px 12px;display:flex;gap:10px;align-items:center">
        <span style="font-size:24px">{icon}</span>
        <span><b style="color:{PAPER}">{title}</b><br><span style="font-size:12px;color:#C9CCDA">{what}</span></span></div>"""
                    for icon, title, what in ideas)
    boss = ""
    if boss_mission:
        boss = f"""<div style="margin-top:14px;background:{AMBER};color:{INK};border-radius:10px;padding:10px 14px;font-weight:700">
          ⭐ {t("Boss level cleared: a custom crew for", "Niveau boss réussi : une équipe sur mesure pour")} “{html.escape(str(boss_mission)[:90])}”</div>"""
    pixel_border = (f"box-shadow:0 0 0 4px {NIGHT},0 0 0 8px {AMBER},0 0 0 12px {NIGHT};")
    _show(f"""<div style="{FONT};max-width:720px;margin:24px 16px;background:{NIGHT};color:{PAPER};border-radius:4px;padding:26px 26px 20px;{pixel_border}">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap">
        <div>
          <div style="font-size:13px;letter-spacing:.12em;color:{AMBER};font-weight:700">{t("CERTIFICATE · AI CREW WORKSHOP", "CERTIFICAT · ATELIER ÉQUIPE D'IA")}</div>
          <div style="font-size:34px;font-weight:900;line-height:1.1;margin-top:6px">{t("Agent Architect", "Architecte d'agents")}</div>
          <div style="font-size:18px;margin-top:8px">{t("awarded to", "décerné à")} <b style="color:{AMBER}">{html.escape(name)}</b></div>
        </div>
        <div style="font-size:54px;line-height:1">🤖</div>
      </div>
      <div style="margin-top:14px;font-size:15px;color:#C9CCDA">{t("Built a crew of AI agents from scratch, and mastered the six big ideas behind real agentic systems:", "A construit une équipe d'agents d'IA de A à Z, et maîtrise les six grandes idées des vrais systèmes d'agents :")}</div>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px;margin-top:12px">{tiles}</div>{boss}
      <div style="display:flex;justify-content:space-between;margin-top:16px;font-size:13px;color:#C9CCDA">
        <span>{date.today().strftime('%d/%m/%Y') if t('en', 'fr') == 'fr' else date.today().strftime('%d %B %Y')}</span><span>{t("Powered by CrewAI · running 100% on this laptop", "Propulsé par CrewAI · 100 % sur cet ordinateur")}</span></div>
    </div>""")
