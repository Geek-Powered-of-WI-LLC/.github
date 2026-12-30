"""Portfolio layout and animation; no network or filesystem writes."""
from unicodedata import combining, east_asian_width
from zoneinfo import ZoneInfo

if __package__:
    from .build_profile_assets import (
        DESKTOP_WIDTH, DETAIL, MOBILE_WIDTH, NARROW_WIDTH, MUTED, ORANGE, RULE, SURFACE, compose,
        font, heading, inset, text,
    )
else:
    from build_profile_assets import (
        DESKTOP_WIDTH, DETAIL, MOBILE_WIDTH, NARROW_WIDTH, MUTED, ORANGE, RULE, SURFACE, compose,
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


def title_wrap(title, font_size, width, max_lines):
    lines = wrap(title, font_size, width, max_lines)
    # Rebalance short last lines (for example, avoid isolating “Rent”).
    if len(lines) > 1 and not lines[-1].endswith("…"):
        while " " in lines[-2] and estimated_width(lines[-1], font_size) < width * .42:
            head, word = lines[-2].rsplit(" ", 1)
            tail = f"{word} {lines[-1]}"
            if estimated_width(tail, font_size) > estimated_width(head, font_size):
                break
            lines[-2:] = [head, tail]
    return lines


# Each drawing uses the same 64-unit coordinate space and two inks as the
# service icons. Unknown feed entries use a document mark.
PROJECT_ART = {
    "geek-powered-photo-booth-available-for-rent": (
        "M3 18h13l5-8h22l5 8h13v36H3zM8 13h6M49 25h5",
        "M45 36a13 13 0 1 1-26 0 13 13 0 1 1 26 0M25 36a7 7 0 0 1 7-7"),
    "preserving-local-journalism-online-for-a-new-generation": (
        "M11 51V7h48v44q0 6-6 6H10q-6 0-6-6V18h7M20 38h11m-11 8h11m8-16h11m-11 8h11m-11 8h11",
        "M20 16h30M20 23h11v8H20z"),
    "scaling-product-listings-with-smart-automation": (
        "M5 24l17-9 17 9v21l-17 9-17-9zM5 24l17 9 17-9M22 33v21",
        "M31 9h15q11 0 11 11v5m-6-6 6 6 6-6M58 36v6q0 11-11 11h-4m6-6-6 6 6 6"),
    "municipal-website-online-payments-for-village-of-argyle": (
        "M3 23 32 6l29 17H3zM10 31v17m12-17v17m12-17v17M4 55h28",
        "M40 44a11 11 0 1 0 22 0 11 11 0 1 0-22 0m6 0 4 4 6-8"),
    "portfolio-town-of-farmington": (
        "M5 12h54v36H5zM32 48v8m-12 0h24",
        "M17 27q15-14 30 0M23 33q9-9 18 0M30 39q2-2 4 0"),
    "digital-signage-for-blanchardville-co-op": (
        "M3 10h44v32H3zM54 18h7v33H17v-3M39 51v6m-9 0h18",
        "M10 34l10-12 7 6 6-5 7 11zM33 16h3"),
    "digital-menus-and-communication-modernization": (
        "M4 9h56v39H4zM32 48v8m-12 0h24M31 20h20m-20 8h15m-15 8h19",
        "M12 19v8q0 6 5 6t5-6v-8m-5 0v21"),
}
DEFAULT_ART = ("M10 5h30l14 14v40H10zM40 5v14h14", "M21 30h22M21 39h22M21 48h12")


def project_art(project, x, y, size):
    outline, signal = PROJECT_ART.get(project.url.rstrip("/").split("/")[-1], DEFAULT_ART)
    return (f'<g transform="translate({x} {y}) scale({size/64})" stroke-width="2.8" '
            f'fill="none" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{outline}" stroke="var(--ink)"/><path d="{signal}" stroke="{ORANGE}"/></g>')


def render(projects, width=DESKTOP_WIDTH):
    if not projects:
        raise ValueError("No portfolio projects to render")
    mobile = width <= MOBILE_WIDTH
    margin = inset(width)
    panel_width = width - 2 * margin
    padding = 14 if mobile else 20
    art_width = 120 if width == DESKTOP_WIDTH else 0
    content_width = panel_width - 2 * padding - art_width
    title_size = font("project", width)
    body_size = font("body", width)
    title_step = title_size + 5
    summary_step = body_size + 6
    panel_y = 20
    title_y = panel_y + 36
    count = len(projects)
    duration = count * 6
    extent = 0
    layouts = []
    max_title_lines = {DESKTOP_WIDTH: 2, NARROW_WIDTH: 4}.get(width, 3)
    for project in projects:
        title_lines = title_wrap(project.title, title_size, content_width, max_title_lines)
        summary_lines = wrap(project.description, body_size, content_width, 5 if mobile else 3)
        x = margin + padding + art_width
        summary_y = title_y + (len(title_lines) - 1) * title_step + 31
        date_y = summary_y + (len(summary_lines) - 1) * summary_step + 29 if summary_lines else summary_y
        extent = max(date_y, extent)
        content = []
        for line, value in enumerate(title_lines):
            # Reserve some tolerance for wider bold fallback faces. Shorter
            # lines retain their natural tracking.
            estimate = estimated_width(value, title_size)
            fit = round(estimate * .96) if estimate > content_width * .87 else None
            content.append(text(x, title_y + line * title_step, value, title_size, weight=600, length=fit))
        content.extend(text(x, summary_y + line * summary_step, value, body_size, MUTED)
                       for line, value in enumerate(summary_lines))
        content.append(text(x, date_y, project_date(project), font("metadata", width), DETAIL))
        layouts.append((project, date_y, "".join(content)))

    panel_height = max(extent + 21 - panel_y, 148 if art_width else 0)
    # Center each complete block in the tallest slide's frame. The artwork,
    # viewport and counter remain anchored across the entire rotation.
    slides = []
    for index, (project, date_y, content) in enumerate(layouts):
        art = project_art(project, margin+33, panel_y+(panel_height-78)/2, 78) if art_width else ""
        block = f'<g transform="translate(0 {(extent-date_y)/2})">{content}</g>'
        slides.append(f'<g transform="translate({-index * panel_width} 0)">{art}{block}</g>')
    styles = ""
    status = ""
    if count > 1:
        # The slide and status return to project one at the same boundary.
        # Only the project track moves. Status changes after each transition.
        slides.append(f'<g transform="translate({-count * panel_width} 0)">{slides[0]}</g>')
        keyframes = []
        indicators = []
        bar_width = 45 if width == NARROW_WIDTH else (65 if mobile else 124)
        bar_end = width - margin - 68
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
                f'<rect x="{x}" y="-7" width="{bar_width * (index + 1) / count:.3f}" height="2" fill="{ORANGE}"/>'
                + text(width - margin, -1, f"{index + 1:02d} / {count:02d}",
                       font("metadata", width), DETAIL, anchor="end")
                + "</g>"
            )
        keyframes.append(f"100%{{transform:translateX({count * panel_width}px)}}")
        styles += ("@keyframes portfolio{" + "".join(keyframes) + "}"
                   f".track{{animation:portfolio {duration}s ease-in-out infinite}}"
                   "@media(prefers-reduced-motion:reduce){.track,.status{animation:none}}")
        status = (f'<g id="portfolio-status"><rect x="{bar_end - bar_width}" y="-7" '
                  f'width="{bar_width}" height="2" fill="{RULE}"/>{"".join(indicators)}</g>')

    portfolio = f"""<defs><clipPath id="portfolio-clip"><rect x="{margin}" y="{panel_y}" width="{panel_width}" height="{panel_height}" rx="8"/></clipPath>
<style>{styles}</style></defs>
{heading("Portfolio", width)}
<rect x="{margin}" y="{panel_y}" width="{panel_width}" height="{panel_height}" rx="8" fill="{SURFACE}" stroke="{RULE}"/>
<g clip-path="url(#portfolio-clip)"><g class="track">{"".join(slides)}</g></g>
{status}"""
    return compose(portfolio, panel_y + panel_height + 14, width)
