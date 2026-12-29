# Public organization profile maintenance

The public organization renders `profile/README.md` in this repository. The root README is independent.

## Graphics

- The company logo is the [public website logo](https://geekpowered.com/wp-content/uploads/2025/07/Geek-Vertical-Lockup-Contrast.png).
- `scripts/build_profile_assets.py` owns the static sections, layout, theme, engineering stack, assurance principles, standards groups and shared SVG helpers. `scripts/portfolio_svg.py` owns the portfolio visuals and animation. `scripts/update_portfolio.py` handles data retrieval, validation, README generation and file updates. Each SVG is self-contained: vector logos and moving technology tiles are defined once and reused with local SVG references.
- `assets-source/technologies.json` is the source of the technology labels, brand colors and vector paths. Marks are from [Simple Icons](https://github.com/simple-icons/simple-icons/tree/develop/icons) except the WooCommerce and Docker marks from [Devicon](https://github.com/devicons/devicon/tree/master/icons). The Devicon MIT notice is included in `assets-source/devicon-LICENSE.txt`. Brand names and marks identify technologies, not partnerships or endorsements.
- Technologies were checked against company repository documentation, package manifests and source file types, and the public website. The public profile includes only general technology names, not private repository names, architecture details, or infrastructure identifiers. The capability overview describes services; a separate engineering stack showcases AI and agent engineering, software engineering, data and integrations, infrastructure, and platform engineering. AI leads with a restrained editorial highlight, while the other disciplines are open groups. Both graphic and text expose all five disciplines. Agent orchestration, MCP tool extensions, model integration work, and repository-scoped agent workflows support the AI focus. Language manifests, application source, CI/CD workflow definitions and infrastructure documentation support the other groupings. WordPress remains in the banner stream, not the featured engineering disciplines. Recheck evidence before adding technologies.
- Desktop (720-unit viewBox) and mobile (480-unit viewBox) variants are embedded in `picture` elements; the latter is selected at viewport widths up to 600px. The narrower desktop viewBox makes the graphic readable even in a roughly 520px-wide profile column. The primary graphic contains identity, four service capabilities, five engineering disciplines, separate Security and Reliability principles, status-qualified standards, and portfolio. The representative fixture has a regression budget of 1300px at 520px image width and 1660px at 328px image width. The expanded scope intentionally takes more space than the prior condensed profile. Shared type tokens enforce tagline > section > capability > supporting text; the main body stays regular weight. The two moving technology strips flank the logo on the same vertical band with a centre-and-edge fade. Section spacing, rather than repeated rules, organizes the continuous surface. Fuller capability, stack, assurance, and standards detail is available in the collapsed text alternative. CSS inside the self-contained SVGs provides the looping technology stream and project transitions; animations are disabled under the reduced-motion preference. Static renderers show the first project, and the expandable project list retains normal links and descriptions. The portfolio and technology tracks both move left to right. The portfolio duplicates the first slide at the leftmost end so the loop resets at an identical frame. The portfolio uses a compact stationary inset frame; the project title leads, followed by its summary and a secondary date; visible summaries can be shortened with an ellipsis and the complete normalized description remains in the project list. It uses a stationary section-header status group labeled Auto-rotating. The progress bar and count remain outside the clipped slide track; they step to the new selection after its transition and are not interactive. Reduced motion disables both moving tracks and the status animation, showing the first item. The README includes a collapsed plain-text profile and all project links as an accessible alternative.

## Engineering assurance

Security and Reliability describe engineering principles, rather than a catalog of services or a claim that all projects implement every control. The public [service descriptions](https://geekpowered.com/) offer network security and recovery services. The engineering profile also reflects reviewed repository evidence of authorization and identity integration, dependency oversight, regression tests, deployment controls, operational health monitoring, and documented backup and restore validation.

Standards & Interoperability separates:

- **Proposed engineering targets:** [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/) for accessibility, [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) for application security verification, and [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final) for secure software development. Actual accessibility changes address keyboard operation, focus, and contrast. These are proposed project-specific targets and references, not a formally adopted universal policy, blanket conformance, or certification.
- **Verified experience:** accessibility improvements (keyboard, focus and contrast), OAuth 2.0 / OpenID Connect identity integrations, and Model Context Protocol tool integrations, supported by implementation evidence.
- **Planned architecture:** OpenAPI 3.1 and JSON Schema, documented as architectural choices for planned development rather than established organization-wide standards.

The graphic and expandable text profile share the same capabilities, engineering disciplines, and assurance practice definitions. The graphic summarizes standards under the same explicit status groups; the text version explains each standard’s purpose. Keep statuses explicit when updating the standards list. The profile is not an audit, certification, compliance attestation, or security guarantee; requirements and verification belong to each project's scope.

## Portfolio

The source is the [published portfolio](https://geekpowered.com/portfolio/). The generator reads the portfolio category's public [RSS feed](https://geekpowered.com/category/portfolio-projects/feed/), validates and deduplicates project URLs, sorts by publication date, and renders up to 30 items supplied by the feed in both SVG variants. The feed may impose a smaller item limit; no separate catalog or dependency is introduced. SVG images cannot expose independent interactive links in GitHub Markdown. Real, equally weighted and left-aligned links in a regular Markdown-compatible paragraph sit directly below the unified composition: [Contact Us](https://geekpowered.com/consultation/) opens the inquiry form, [Who We Are](https://geekpowered.com/) opens the main company landing page, and [Portfolio](https://geekpowered.com/portfolio/) opens the full project list; individual project links, dates and descriptions are in the expandable list. The seven current titles, publication dates, links and summary claims were checked against the public portfolio and project pages. The initial fixture represents all seven projects verified on the public portfolio page. Future excerpts come directly from the published RSS descriptions.

### Local development

Use the committed `assets-source/portfolio.json` snapshot for layout edits. It contains the normalized public project data from the last successful refresh (initially seeded from the seven-project sample), so ordinary design iterations do not need network access or overwrite newer projects with an old test fixture.

```sh
# Rebuild the desktop/mobile SVGs and README only if their content changed.
python3 scripts/update_portfolio.py --offline

# Validate the generated artifacts without writing files.
python3 scripts/update_portfolio.py --check

# Run the unit tests.
python3 -m unittest discover -s tests -v
```

To refresh live project data, run `python3 scripts/update_portfolio.py` without flags. The daily workflow commits the normalized portfolio snapshot together with any changed SVGs and README.

The test fixture is for deliberate test scenarios only: `python3 scripts/update_portfolio.py --fixture tests/portfolio.xml` resets the outputs and snapshot to the seven-project offline sample. It is manually reconstructed from the public site rather than a live RSS capture. Do not use it for routine design work.

## Actions

`update-portfolio.yml` runs daily at 13:23 UTC or via manual dispatch on the default branch. It tests and updates the generated profile files using only Python's standard library, then commits changed files with the built-in token and job-scoped `contents: write`. It never bypasses branch protection or force-pushes. Failures leave the last committed project showcase available.

Check the first live refresh and public profile after deployment. The RSS endpoint was not accessible from the authoring environment; the seven seed project pages were verified. GitHub's actual picture media-query handling and animation should be checked on the public profile in light/dark themes and narrow viewports. The SVGs contain no external references or scripts.
