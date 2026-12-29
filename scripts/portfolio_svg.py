"""Portfolio layout and animation; no network or filesystem writes."""
import textwrap

if __package__:
    from .build_profile_assets import compose, ORANGE, MUTED, text
else:
    from build_profile_assets import compose, ORANGE, MUTED, text


def render(projects, mobile: bool = False) -> str:
    if not projects:
        raise ValueError("No portfolio projects to render")
    w = 480 if mobile else 960
    count = len(projects)
    slides, statuses, status_css = [], [], []
    content_bottom = 0
    for index, project in enumerate(projects):
        title_lines = textwrap.wrap(project.title, width=29 if mobile else 48,
                                    max_lines=3 if mobile else 2, placeholder="…")
        summary_lines = textwrap.wrap(project.description, width=42 if mobile else 82,
                                      max_lines=4 if mobile else 3, placeholder="…")
        pub = f"{project.published.strftime('%B')} {project.published.day}, {project.published.year}"
        slide = f'<g transform="translate({-index*w} 0)">'
        slide += text(32, 81, pub, 17 if mobile else 18, MUTED, 600)
        y = 111
        for line in title_lines:
            slide += text(32, y, line, 25 if mobile else 29, weight=700)
            y += 29 if mobile else 33
        y += 2
        for line in summary_lines:
            slide += text(32, y, line, 19 if mobile else 20, MUTED)
            y += 23 if mobile else 24
        content_bottom = max(content_bottom, y - (23 if mobile else 24))
        slides.append(slide+"</g>")

    # Shared height adapts to the longest visible project; the status strip is
    # outside the moving track and remains in one place for every slide.
    status_y = max(174 if mobile else 153, content_bottom + 29)
    h = status_y + 31
    barw = 100 if mobile else 168
    for index in range(count):
        statuses.append(
            f'<g class="status status-{index}" opacity="{1 if index==0 else 0}">'
            f'<rect x="32" y="{status_y-7}" width="{barw*(index+1)/count:.3f}" height="3" rx="1.5" fill="{ORANGE}"/>'
            + text(w-32,status_y,f"Project {index+1:02d} of {count:02d}",17 if mobile else 18,MUTED,600,"end")
            + '</g>'
        )
        if count > 1:
            # Change only after the incoming project settles. Use discrete
            # animation, not translated indicators or clickable-looking dots.
            start, end = index/count*100, (index+1)/count*100
            frames = (f"0%{{opacity:0}}{start:.5f}%{{opacity:1}}" if index else "0%{opacity:1}")
            frames += f"{end:.5f}%{{opacity:0}}" if index < count-1 else "100%{opacity:1}"
            status_css.append(f"@keyframes status-{index}{{{frames}}}.status-{index}{{animation:status-{index} {count*6}s steps(1,end) infinite}}")

    # Place slides to the left of the first, then move the track positively.
    # Duplicate the first at the leftmost end for a seamless loop.
    keyframes = []
    for n in range(count):
        start, hold = n/count*100, (n+.9)/count*100
        keyframes.append(f"{start:.5f}%,{hold:.5f}%{{transform:translateX({n*w}px)}}")
    keyframes.append(f"100%{{transform:translateX({count*w}px)}}")
    css = ("@keyframes portfolio{" + "".join(keyframes) + "} "
           f".track{{animation:portfolio {count*6}s ease-in-out infinite}} "
           + "".join(status_css)
           + "@media(prefers-reduced-motion:reduce){.track,.status{animation:none}.motion-label{display:none}.static-label{display:inline}}") if count > 1 else ""
    body = "".join(slides)
    if count > 1:
        body += f'<g transform="translate({-count*w} 0)">{slides[0]}</g>'
    portfolio = f"""<defs><clipPath id="portfolio-clip"><rect x="5" y="62" width="{w-5}" height="{status_y-78}"/></clipPath><style>{css}</style></defs>
{text(32,48,"Portfolio",30 if mobile else 34,weight=700)}
<g clip-path="url(#portfolio-clip)"><g class="track">{body}</g></g>
<g id="portfolio-status"><rect x="32" y="{status_y-7}" width="{barw}" height="3" rx="1.5" fill="#393e45"/>
<g class="motion-label">{text(32+barw+14,status_y,"Auto-rotating" if count>1 else "Featured project",17 if mobile else 18,MUTED)}</g>
<g class="static-label" display="none">{text(32+barw+14,status_y,"Project showcase",17 if mobile else 18,MUTED)}</g>
{"".join(statuses)}</g>"""
    return compose(portfolio, h, [p.title for p in projects], mobile)
