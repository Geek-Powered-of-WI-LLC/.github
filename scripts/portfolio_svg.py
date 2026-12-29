"""Portfolio layout and animation; no network or filesystem writes."""
import textwrap

if __package__:
    from .build_profile_assets import compose, ORANGE, MUTED, DETAIL, MARGIN, font, text, heading, DESKTOP_WIDTH, MOBILE_WIDTH
else:
    from build_profile_assets import compose, ORANGE, MUTED, DETAIL, MARGIN, font, text, heading, DESKTOP_WIDTH, MOBILE_WIDTH


def wrap_title(title, mobile):
    """Keep real titles readable, avoiding a lone trailing word where possible."""
    width = 25 if mobile else 42
    lines = textwrap.wrap(title,width=width,max_lines=3 if mobile else 2,
                          break_on_hyphens=False,placeholder="…")
    if len(lines)>1 and not lines[-1].endswith("…"):
        # Moving whole words from the previous line cannot make that line
        # wider. Avoid splitting the final word from the title's phrase.
        while len(lines[-1]) < len(lines[-2]) * .55 and " " in lines[-2]:
            head,word = lines[-2].rsplit(" ",1)
            tail = word + " " + lines[-1]
            if len(tail) > width or len(tail) > len(head):
                break
            lines[-2],lines[-1] = head,tail
    return lines


def render(projects, mobile: bool = False) -> str:
    if not projects:
        raise ValueError("No portfolio projects to render")
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    count = len(projects)
    layouts = []
    title_step, summary_step = (31, 27) if mobile else (31, 26)
    for project in projects:
        title_lines = wrap_title(project.title, mobile)
        summary_lines = textwrap.wrap(project.description, width=34 if mobile else 55,
                                      max_lines=4 if mobile else 3, break_on_hyphens=False, placeholder="…")
        pub = f"{project.published.strftime('%B')} {project.published.day}, {project.published.year}"
        # The title is first, followed by summary and a secondary date.
        summary_y = (len(title_lines)-1)*title_step + 29
        date_y = summary_y+(len(summary_lines)-1)*summary_step+28 if summary_lines else (len(title_lines)-1)*title_step+28
        layouts.append((pub,title_lines,summary_lines,summary_y,date_y))

    content_extent = max(item[-1] for item in layouts)
    panel_y = 52
    panel_h = content_extent + 49
    h = panel_y + panel_h + 24
    text_x = MARGIN+16
    slides, statuses, status_css = [], [], []
    barw = 176 if mobile else 208
    barx = w-MARGIN-barw
    for index,(pub,title_lines,summary_lines,summary_y,date_y) in enumerate(layouts):
        y = panel_y + 32 + (content_extent-date_y)/2
        slide = f'<g transform="translate({-index*w} 0)">'
        for k,line in enumerate(title_lines):
            slide += text(text_x,y+k*title_step,line,font("project",mobile),weight=600)
        for k,line in enumerate(summary_lines):
            slide += text(text_x,y+summary_y+k*summary_step,line,font("body",mobile),MUTED,400)
        slide += text(text_x,y+date_y,pub,font("metadata",mobile),DETAIL,400)
        slides.append(slide+"</g>")
        statuses.append(
            f'<g class="status status-{index}" opacity="{1 if index==0 else 0}">'
            f'<rect x="{barx}" y="38" width="{barw*(index+1)/count:.3f}" height="3" rx="1.5" fill="{ORANGE}"/>'
            + text(w-MARGIN,29,f"{index+1:02d} / {count:02d}",17 if mobile else 18,MUTED,weight=400,anchor="end")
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
    portfolio = f"""<defs><clipPath id="portfolio-clip"><rect x="{MARGIN}" y="{panel_y}" width="{w-2*MARGIN}" height="{panel_h}" rx="8"/></clipPath><style>{css}</style></defs>
{heading("Portfolio",w)}
<g id="portfolio-status"><rect x="{barx}" y="38" width="{barw}" height="3" rx="1.5" fill="#393e45"/>
<g class="motion-label">{text(barx,29,"Auto-rotating" if count>1 else "Featured",17 if mobile else 18,MUTED)}</g>
<g class="static-label" display="none">{text(barx,29,"Static preview",17 if mobile else 18,MUTED)}</g>
{"".join(statuses)}</g>
<rect x="{MARGIN}" y="{panel_y}" width="{w-2*MARGIN}" height="{panel_h}" rx="8" fill="#1f2227" stroke="#353a41"/>
<g clip-path="url(#portfolio-clip)"><g class="track">{body}</g></g>"""
    return compose(portfolio, h, [p.title for p in projects], mobile)
