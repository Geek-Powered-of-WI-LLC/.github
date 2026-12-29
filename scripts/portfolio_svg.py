"""Portfolio layout and animation; no network or filesystem writes."""
import textwrap

if __package__:
    from .build_profile_assets import compose, ORANGE, MUTED, text, heading, DESKTOP_WIDTH, MOBILE_WIDTH
else:
    from build_profile_assets import compose, ORANGE, MUTED, text, heading, DESKTOP_WIDTH, MOBILE_WIDTH


def render(projects, mobile: bool = False) -> str:
    if not projects:
        raise ValueError("No portfolio projects to render")
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    count = len(projects)
    layouts = []
    title_step, summary_step = (32, 27) if mobile else (34, 27)
    for project in projects:
        title_lines = textwrap.wrap(project.title, width=25 if mobile else 39,
                                    max_lines=3 if mobile else 2, break_on_hyphens=False, placeholder="…")
        summary_lines = textwrap.wrap(project.description, width=34 if mobile else 53,
                                      max_lines=4 if mobile else 3, break_on_hyphens=False, placeholder="…")
        pub = f"{project.published.strftime('%B')} {project.published.day}, {project.published.year}"
        # Height from date baseline through final text baseline, keeping the
        # date/title and title/summary gaps independent of line count.
        title_y = 35
        summary_y = title_y + (len(title_lines)-1)*title_step + 32
        extent = summary_y + (len(summary_lines)-1)*summary_step if summary_lines else title_y+(len(title_lines)-1)*title_step
        layouts.append((pub, title_lines, summary_lines, title_y, summary_y, extent))

    # A stable editorial frame, not another moving card background. Allocate
    # height to the longest present project and balance shorter content inside.
    content_extent = max(item[-1] for item in layouts)
    panel_y = 72
    panel_h = content_extent + 52
    h = panel_y + panel_h + 20
    text_x = 46 if mobile else 48
    slides, statuses, status_css = [], [], []
    barw = 203 if mobile else 220
    barx = w-32-barw
    for index,(pub,title_lines,summary_lines,title_y,summary_y,extent) in enumerate(layouts):
        y = panel_y + 27 + (content_extent-extent)/2
        slide = f'<g transform="translate({-index*w} 0)">'
        slide += text(text_x,y,pub,20,ORANGE,600)
        for k,line in enumerate(title_lines):
            slide += text(text_x,y+title_y+k*title_step,line,28 if mobile else 29,weight=700)
        for k,line in enumerate(summary_lines):
            slide += text(text_x,y+summary_y+k*summary_step,line,22 if mobile else 23,MUTED)
        slides.append(slide+"</g>")
        statuses.append(
            f'<g class="status status-{index}" opacity="{1 if index==0 else 0}">'
            f'<rect x="{barx}" y="43" width="{barw*(index+1)/count:.3f}" height="4" rx="2" fill="{ORANGE}"/>'
            + text(w-32,32,f"{index+1:02d} / {count:02d}",19 if mobile else 20,weight=700,anchor="end")
            + '</g>'
        )
        if count > 1:
            # Status stays fixed and steps only after the incoming slide settles.
            start, end = index/count*100, (index+1)/count*100
            frames = (f"0%{{opacity:0}}{start:.5f}%{{opacity:1}}" if index else "0%{opacity:1}")
            frames += f"{end:.5f}%{{opacity:0}}" if index < count-1 else "100%{opacity:1}"
            status_css.append(f"@keyframes status-{index}{{{frames}}}.status-{index}{{animation:status-{index} {count*6}s steps(1,end) infinite}}")

    # Slides continue to enter from the left and exit to the right. Duplicating
    # the first slide makes the positive-direction wrap seamless.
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
    portfolio = f"""<defs><clipPath id="portfolio-clip"><rect x="32" y="{panel_y}" width="{w-64}" height="{panel_h}" rx="8"/></clipPath><style>{css}</style></defs>
{heading("Portfolio",w)}
<g id="portfolio-status"><rect x="{barx}" y="43" width="{barw}" height="4" rx="2" fill="#393e45"/>
<g class="motion-label">{text(barx,32,"Auto-rotating" if count>1 else "Featured project",19 if mobile else 20,MUTED)}</g>
<g class="static-label" display="none">{text(barx,32,"Project showcase",19 if mobile else 20,MUTED)}</g>
{"".join(statuses)}</g>
<rect x="32" y="{panel_y}" width="{w-64}" height="{panel_h}" rx="8" fill="#1f2227" stroke="#353a41"/>
<g clip-path="url(#portfolio-clip)"><g class="track">{body}</g></g>"""
    return compose(portfolio, h, [p.title for p in projects], mobile)
