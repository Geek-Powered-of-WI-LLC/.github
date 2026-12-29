"""Portfolio layout and animation; no network or filesystem writes."""
import textwrap

if __package__:
    from .build_profile_assets import compose, ORANGE, MUTED, text
else:
    from build_profile_assets import compose, ORANGE, MUTED, text


def render(projects, mobile: bool = False) -> str:
    if not projects:
        raise ValueError("No portfolio projects to render")
    w, h = (480, 306) if mobile else (960, 265)
    slides = []
    for index, project in enumerate(projects):
        # Character bounds deliberately leave room for proportional text.
        title_lines = textwrap.wrap(project.title, width=29 if mobile else 48,
                                    max_lines=3 if mobile else 2, placeholder="…")
        summary_lines = textwrap.wrap(project.description, width=44 if mobile else 82,
                                      max_lines=4 if mobile else 3, placeholder="…")
        pub = f"{project.published.strftime('%B')} {project.published.day}, {project.published.year}"
        slide = f'<g transform="translate({-index*w} 0)">'
        slide += text(32, 84, pub, 16, MUTED, 600)
        y = 115
        for line in title_lines:
            slide += text(32, y, line, 24 if mobile else 29, weight=700)
            y += 26 if mobile else 31
        y += 4
        for line in summary_lines:
            slide += text(32, y, line, 17 if mobile else 19, MUTED)
            y += 20
        # An ordinal progress bar, not dots that resemble interactive controls.
        barw=126 if mobile else 168
        slide += f'<rect x="32" y="{h-24}" width="{barw}" height="3" rx="1.5" fill="#393e45"/><rect x="32" y="{h-24}" width="{barw*(index+1)/len(projects)}" height="3" rx="1.5" fill="{ORANGE}"/>'
        slide += text(w-32, h-17, f"Project {index+1:02d} of {len(projects):02d}", 15, MUTED, 600, "end")
        slides.append(slide+"</g>")
    # Place slides to the left of the first, then move the track positively.
    # Duplicate the first at the leftmost end for a seamless loop. Each slide
    # holds for 5.4s and transitions for .6s. No scripts or remote references.
    count = len(projects)
    keyframes = []
    for n in range(count):
        start, hold = n/count*100, (n+.9)/count*100
        keyframes.append(f"{start:.5f}%,{hold:.5f}%{{transform:translateX({n*w}px)}}")
    keyframes.append(f"100%{{transform:translateX({count*w}px)}}")
    css = ("@keyframes portfolio{" + "".join(keyframes) + "} "
           f".track{{animation:portfolio {count*6}s ease-in-out infinite}} "
           "@media(prefers-reduced-motion:reduce){.track{animation:none}}") if count > 1 else ""
    body = "".join(slides)
    if count > 1:
        body += f'<g transform="translate({-count*w} 0)">{slides[0]}</g>'
    portfolio = f"""<defs><clipPath id="portfolio-clip"><rect x="5" y="62" width="{w-5}" height="{h-62}"/></clipPath><style>{css}</style></defs>
{text(32,48,"Portfolio",30 if mobile else 34,weight=700)}

<g clip-path="url(#portfolio-clip)"><g class="track">{body}</g></g>"""
    return compose(portfolio, h, [p.title for p in projects], mobile)
