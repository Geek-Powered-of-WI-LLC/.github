"""Portfolio layout and animation; no network or filesystem writes."""
from unicodedata import combining, east_asian_width
from zoneinfo import ZoneInfo

if __package__:
    from .build_profile_assets import (
        DETAIL, FEATURES, INK, LAYOUTS, MUTED, ORANGE, RULE, compose, heading, rect, text,
    )
else:
    from build_profile_assets import (
        DETAIL, FEATURES, INK, LAYOUTS, MUTED, ORANGE, RULE, compose, heading, rect, text,
    )

SITE_TIMEZONE = ZoneInfo("America/Chicago")


def project_date(project):
    date = project.published.astimezone(SITE_TIMEZONE)
    return f"{date:%B} {date.day}, {date.year}"


def estimated_width(value, font_size):
    """Conservative wrap widths for the embedded face and common fallbacks."""
    width = 0
    for char in value:
        if combining(char):
            continue
        if char in " ilI.,:;!|'’":
            width += .34
        elif char in "MW@%—…":
            width += 1.02
        elif char in "mw&":
            width += .87
        elif char.isascii():
            width += .72 if char.isupper() else .55
        else:
            width += 1.24 if east_asian_width(char) in "WF" else .95
    return width * font_size


def wrap(value, font_size, max_width, max_lines):
    """Wrap to the panel width, shortening exceptional words and excerpts."""
    lines = []
    line = ""
    for word in value.split():
        candidate = f"{line} {word}" if line else word
        if estimated_width(candidate, font_size) <= max_width:
            line = candidate
            continue
        if line and len(lines) < max_lines - 1:
            lines.append(line)
            line = word
            if estimated_width(line, font_size) <= max_width:
                continue
        # Leave room for the ellipsis. Prefer a whole-word ending unless the
        # next word itself exceeds the entire width.
        if not line:
            line = word
        while estimated_width(line + "…", font_size) > max_width:
            line = line.rsplit(" ", 1)[0] if " " in line else line[:-1]
        return lines + [line.rstrip("…") + "…"]
    return lines + [line] if line else lines


def title_wrap(title, font_size, width, mobile):
    lines = wrap(title, font_size, width, 3 if mobile else 2)
    # Rebalance short last lines (for example, avoid isolating “Rent”).
    if len(lines) > 1 and not lines[-1].endswith("…"):
        while " " in lines[-2] and estimated_width(lines[-1], font_size) < width * .42:
            head, word = lines[-2].rsplit(" ", 1)
            tail = f"{word} {lines[-1]}"
            if estimated_width(tail, font_size) > estimated_width(head, font_size):
                break
            lines[-2:] = [head, tail]
    return lines


def render(projects, mobile=False, *, layout=None, captions=None):
    if not projects:
        raise ValueError("No portfolio projects to render")
    layout = layout or LAYOUTS["mobile" if mobile else "desktop"]
    captions = captions or {}
    phone = layout.width <= 300
    margin = layout.margin
    panel_width = layout.width - 2 * margin
    padding = 12 if phone else 19
    content_width = panel_width - 2 * padding
    x = margin + padding
    panel_y = layout.heading + (12 if phone else 16)
    count = len(projects)
    duration = count * 6
    extent = 0
    cards, markers, signals = [], [], []
    styles = ""
    for index, project in enumerate(projects):
        info = captions.get(project.url, {})
        title = info.get("title", project.title)
        area = info.get("area")
        title_lines = title_wrap(title, layout.project, content_width, phone)
        summary_lines = wrap(project.description, layout.body, content_width, 5 if phone else 3)
        y = panel_y + padding + layout.project
        content = []
        for line in title_lines:
            content.append(text(x, y, line, layout.project, weight=660))
            y += layout.project + 5
        for line in summary_lines:
            content.append(text(x, y, line, layout.body, MUTED))
            y += layout.body + 6
        y += 6
        when = project.published.astimezone(SITE_TIMEZONE)
        date = when.strftime("%b %Y") if phone else project_date(project)
        if area:
            number = next(i for i, item in enumerate(FEATURES) if item[0] == area)
            signals.append((number, index))
        extent = max(y, extent)
        cards.append((content, area, date))
    # Fix both metadata baselines to the longest summary, even during the loop.
    slides = []
    for index, (content, area, date) in enumerate(cards):
        if area:
            content.append(text(x, extent, area, layout.small, ORANGE, weight=570))
        content.append(text(margin+panel_width-padding, extent, date, layout.small, DETAIL, anchor="end"))
        slides.append(f'<g transform="translate({-index * panel_width} 0)">{"".join(content)}</g>')
    panel_height = extent - panel_y + padding + 4
    if count > 1:
        # Duplicate the opening project after the last to hide the loop boundary.
        slides.append(f'<g transform="translate({-count * panel_width} 0)">{slides[0]}</g>')
        keyframes = []
        for index in range(count):
            start, hold, end = (index / count * 100, (index + .89) / count * 100,
                                (index + 1) / count * 100)
            keyframes.append(f"{start:.8f}%,{hold:.8f}%{{transform:translateX({index * panel_width}px)}}")
            frames = (f"0%{{opacity:0}}{start:.8f}%{{opacity:1}}" if index else "0%{opacity:1}")
            frames += f"{end:.8f}%{{opacity:0}}" if index < count - 1 else "100%{opacity:1}"
            styles += (f"@keyframes status-{index}{{{frames}}}"
                       f".status-{index}{{animation:status-{index} {duration}s steps(1,end) infinite}}")
            markers.append(
                f'<g class="status status-{index}" opacity="{1 if index == 0 else 0}">'
                + text(layout.width-margin, layout.heading, f"{index + 1:02d} / {count:02d}",
                       layout.small, DETAIL, anchor="end", mono=True) + "</g>"
            )
        keyframes.append(f"100%{{transform:translateX({count * panel_width}px)}}")
        styles += ("@keyframes portfolio{" + "".join(keyframes) + "}"
                   f".track{{animation:portfolio {duration}s cubic-bezier(.65,0,.35,1) infinite}}"
                   "@keyframes dwell{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
                   ".timer{animation:dwell 6s linear infinite}"
                   "@media(prefers-reduced-motion:reduce){.track,.status{animation:none}.timer{animation:none;display:none}}")
    # Keep the discipline and counter on the same clock as the slide.
    for i in range(len(FEATURES)):
        relevant = [j for k, j in signals if k == i]
        if not relevant:
            continue
        frames = []
        for j in range(count):
            frames.append(f'{j*100/count:.8f}%{{fill:{ORANGE if j in relevant else INK}}}')
        styles += (f'@keyframes area{i}{{{"".join(frames)}}}'
                   f'#capability-{i} text:first-child{{fill:{ORANGE if 0 in relevant else INK};'
                   f'animation:area{i} {duration}s steps(1,end) infinite}}'
                   f'@media(prefers-reduced-motion:reduce){{#capability-{i} text:first-child{{animation:none}}}}')
    indicator = ""
    if count > 1:
        indicator = (f'<g transform="translate({margin} {panel_y+panel_height-2})">'
                     + rect(0,0,panel_width,2,ORANGE,'class="timer"') + '</g>')
    portfolio = f"""<defs><clipPath id="portfolio-clip">{rect(margin,panel_y,panel_width,panel_height,"white",'rx="4"')}</clipPath>
<style>{styles}</style></defs>
{heading("Portfolio", layout)}
{rect(margin,panel_y,panel_width,panel_height,"#202329",'rx="4" stroke="#393d44"')}
<g clip-path="url(#portfolio-clip)"><g class="track">{"".join(slides)}</g></g>
<g id="portfolio-status">{indicator}{"".join(markers)}</g>"""
    return compose(portfolio, panel_y + panel_height + margin, layout)
