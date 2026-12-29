# Public organization profile maintenance

The public organization renders `profile/README.md` in this repository. The root README is independent.

## Graphics

- The company logo is the [public website logo](https://geekpowered.com/wp-content/uploads/2025/07/Geek-Vertical-Lockup-Contrast.png).
- `scripts/build_profile_assets.py` owns the static sections, layout, theme, core technologies and shared SVG helpers. `scripts/portfolio_svg.py` owns the portfolio visuals and animation. `scripts/update_portfolio.py` handles data retrieval, validation, README generation and file updates. Each SVG is self-contained: vector logos and moving technology tiles are defined once and reused with local SVG references.
- `assets-source/technologies.json` is the source of the technology labels, brand colors and vector paths. Marks are from [Simple Icons](https://github.com/simple-icons/simple-icons/tree/develop/icons) except the WooCommerce mark from [Devicon](https://github.com/devicons/devicon/blob/master/icons/woocommerce/woocommerce-plain.svg). The Devicon MIT notice is included in `assets-source/devicon-LICENSE.txt`. Brand names and marks identify technologies, not partnerships or endorsements.
- Technologies were checked against company repository documentation, package manifests and source file types, and the public website. The public profile includes only general technology names, not private repository names, architecture details, or infrastructure identifiers. The six core cards cover operating systems (Linux), infrastructure (Proxmox), web platforms (WordPress), backend (PHP), frontend (JavaScript / Vue), and delivery (GitHub Actions). The broader verified set remains in the banner stream. Recheck evidence before adding technologies.
- Desktop and mobile variants are embedded in `picture` elements. CSS inside the self-contained SVGs provides the looping technology stream and project transitions; animations are disabled under the reduced-motion preference. Static renderers show the first project, and the expandable project list retains normal links and descriptions. The portfolio and technology tracks both move left to right. The portfolio duplicates the first slide at the leftmost end so the loop resets at an identical frame. The portfolio uses a stationary inset frame and a compact section-header status group. The progress bar and count remain outside the clipped slide track; they step to the new selection after its transition and are not interactive. Reduced motion disables both moving tracks and the status animation, showing the first item. The README includes a collapsed plain-text profile and all project links as an accessible alternative.

- Security wording reflects the [public service descriptions](https://geekpowered.com/): network and firewall hardening, backup solutions, and disaster recovery. The site also explicitly offers ongoing managed IT support. The Protect and Recover labels organize the offered services, not certification, guarantees, or a universal deployment policy.

## Portfolio

The source is the [published portfolio](https://geekpowered.com/portfolio/). The generator reads the portfolio category's public [RSS feed](https://geekpowered.com/category/portfolio-projects/feed/), validates and deduplicates project URLs, sorts by publication date, and renders up to 30 items supplied by the feed in both SVG variants. The feed may impose a smaller item limit; no separate catalog or dependency is introduced. SVG images cannot expose independent interactive links in GitHub Markdown. Real, equally weighted and left-aligned links sit directly below the unified composition: [Contact Us](https://geekpowered.com/consultation/) opens the inquiry form, [Who We Are](https://geekpowered.com/) opens the main company landing page, and [Portfolio](https://geekpowered.com/portfolio/) opens the full project list; individual project links and descriptions are in the expandable list. The seven current titles, publication dates, links and summary claims were checked against the public portfolio and project pages. The initial fixture represents all seven projects verified on the public portfolio page. Future excerpts come directly from the published RSS descriptions.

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
