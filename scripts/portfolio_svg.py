"""Portfolio layout and animation; no network or filesystem writes."""
from unicodedata import combining, east_asian_width
from zoneinfo import ZoneInfo

if __package__:
    from .build_profile_assets import (
        DESKTOP_WIDTH, DETAIL, MOBILE_WIDTH, MUTED, ORANGE, RULE, compose,
        font, heading, inset, text,
    )
else:
    from build_profile_assets import (
        DESKTOP_WIDTH, DETAIL, MOBILE_WIDTH, MUTED, ORANGE, RULE, compose,
        font, heading, inset, text,
    )

SITE_TIMEZONE = ZoneInfo("America/Chicago")


def project_date(project):
    date = project.published.astimezone(SITE_TIMEZONE)
    return f"{date:%B} {date.day}, {date.year}"


def estimated_width(value, font_size):
    """Conservative Arial/Helvetica wrap widths with room for font fallback."""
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


def render(projects, mobile=False):
    if not projects:
        raise ValueError("No portfolio projects to render")
    width = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    margin = inset(mobile)
    panel_width = width - 2 * margin
    padding = 16 if mobile else 22
    content_width = panel_width - 2 * padding
    title_size = font("project", mobile)
    body_size = font("body", mobile)
    title_step = 31
    summary_step = 27 if mobile else 25
    panel_y = 48
    title_y = panel_y + 35
    count = len(projects)
    duration = count * 6
    extent = 0
    slides = []
    for index, project in enumerate(projects):
        title_lines = title_wrap(project.title, title_size, content_width, mobile)
        summary_lines = wrap(project.description, body_size, content_width, 4 if mobile else 3)
        x = margin + padding
        summary_y = title_y + (len(title_lines) - 1) * title_step + 31
        date_y = summary_y + (len(summary_lines) - 1) * summary_step + 29 if summary_lines else summary_y
        extent = max(date_y, extent)
        content = [text(x, title_y + line * title_step, value, title_size, weight=600)
                   for line, value in enumerate(title_lines)]
        content.extend(text(x, summary_y + line * summary_step, value, body_size, MUTED)
                       for line, value in enumerate(summary_lines))
        content.append(text(x, date_y, project_date(project), font("metadata", mobile), DETAIL))
        slides.append(f'<g transform="translate({-index * panel_width} 0)">{"".join(content)}</g>')

    footer_y = extent + 7
    panel_height = footer_y + (32 if count > 1 else 12) - panel_y
    styles = ""
    status = ""
    if count > 1:
        # The slide and status return to project one at the same boundary.
        # Only the project track moves. Status changes after each transition.
        slides.append(f'<g transform="translate({-count * panel_width} 0)">{slides[0]}</g>')
        keyframes = []
        indicators = []
        bar_width = 106 if mobile else 124
        bar_end = width - margin - padding - 83
        for index in range(count):
            start, hold, end = (index / count * 100, (index + .86) / count * 100,
                                (index + 1) / count * 100)
            keyframes.append(f"{start:.8f}%,{hold:.8f}%{{transform:translateX({index * panel_width}px)}}")
            frames = (f"0%{{opacity:0}}{start:.8f}%{{opacity:1}}" if index else "0%{opacity:1}")
            frames += f"{end:.8f}%{{opacity:0}}" if index < count - 1 else "100%{opacity:1}"
            styles += (f"@keyframes status-{index}{{{frames}}}"
                       f".status-{index}{{animation:status-{index} {duration}s steps(1,end) infinite}}")
            x = bar_end - bar_width
            indicators.append(
                f'<g class="status status-{index}" opacity="{1 if index == 0 else 0}">'
                f'<rect x="{x}" y="{footer_y + 12}" width="{bar_width * (index + 1) / count:.3f}" height="2" fill="{ORANGE}"/>'
                + text(width - margin - padding, footer_y + 18, f"{index + 1:02d} / {count:02d}",
                       font("metadata", mobile), DETAIL, anchor="end")
                + "</g>"
            )
        keyframes.append(f"100%{{transform:translateX({count * panel_width}px)}}")
        styles += ("@keyframes portfolio{" + "".join(keyframes) + "}"
                   f".track{{animation:portfolio {duration}s ease-in-out infinite}}"
                   "@media(prefers-reduced-motion:reduce){.track,.status{animation:none}}")
        status = (f'<g id="portfolio-status"><rect x="{bar_end - bar_width}" y="{footer_y + 12}" '
                  f'width="{bar_width}" height="2" fill="{RULE}"/>{"".join(indicators)}</g>')

    portfolio = f"""<defs><clipPath id="portfolio-clip"><rect x="{margin}" y="{panel_y}" width="{panel_width}" height="{panel_height}" rx="8"/></clipPath>
<style>{styles}</style></defs>
{heading("Portfolio", mobile)}
<rect x="{margin}" y="{panel_y}" width="{panel_width}" height="{panel_height}" rx="8" fill="#202329" stroke="{RULE}"/>
<g clip-path="url(#portfolio-clip)"><g class="track">{"".join(slides)}</g></g>
{status}"""
    return compose(portfolio, panel_y + panel_height + 27, mobile)
