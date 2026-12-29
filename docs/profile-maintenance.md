# Public organization profile maintenance

The public organization renders `profile/README.md` in this repository. The root README is independent.

## Graphics

- The company logo is the [public website logo](https://geekpowered.com/wp-content/uploads/2025/07/Geek-Vertical-Lockup-Contrast.png).
- `scripts/build_profile_assets.py` defines the static sections of one continuous profile SVG. `scripts/update_portfolio.py` composes the desktop and mobile variants with the portfolio animation. Both generated SVGs are self-contained.
- `assets-source/technologies.json` is the source of the technology labels, brand colors and vector paths. Marks are from [Simple Icons](https://github.com/simple-icons/simple-icons/tree/develop/icons) except the WooCommerce mark from [Devicon](https://github.com/devicons/devicon/blob/master/icons/woocommerce/woocommerce-plain.svg). The Devicon MIT notice is included in `assets-source/devicon-LICENSE.txt`. Brand names and marks identify technologies, not partnerships or endorsements.
- Technologies were checked against company repository documentation, package manifests and source file types, and the public website. The public profile includes only general technology names, not private repository names, architecture details, or infrastructure identifiers. The six core cards cover operating systems (Linux), infrastructure (Proxmox), web platforms (WordPress), backend (PHP), frontend (JavaScript / Vue), and delivery (GitHub Actions). The broader verified set remains in the banner stream. Recheck evidence before adding technologies.
- Desktop and mobile variants are embedded in `picture` elements. CSS inside the self-contained SVGs provides the looping technology stream and project transitions; animations are disabled under the reduced-motion preference. Static renderers show the first project, and the expandable project list retains normal links and descriptions. The portfolio and technology tracks both move left to right. The portfolio duplicates the first slide at the leftmost end so the loop resets at an identical frame. Its ordinal progress bar is not interactive.

- Security wording reflects the [public service descriptions](https://geekpowered.com/): network and firewall hardening, backup solutions, and disaster recovery. This describes offered practices, not certification, guarantees, or a universal deployment policy.

## Portfolio

The source is the [published portfolio](https://geekpowered.com/portfolio/). The generator reads the portfolio category's public [RSS feed](https://geekpowered.com/category/portfolio-projects/feed/), validates and deduplicates project URLs, sorts by publication date, and renders up to 30 items supplied by the feed in both SVG variants. The feed may impose a smaller item limit; no separate catalog or dependency is introduced. SVG images cannot expose independent interactive links in GitHub Markdown. Real website, portfolio and contact links sit directly below the unified composition; individual project links and descriptions are in the expandable list. The initial fixture represents all seven projects verified on the public portfolio page. Future excerpts come directly from the published RSS descriptions.

Run from the repository root:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/update_portfolio.py
git diff
```

For offline testing, use `python3 scripts/update_portfolio.py --fixture tests/portfolio.xml`. This resets the generated showcase and list to the seven-project offline sample; the sample is manually reconstructed from the public site rather than a live RSS capture.

## Actions

`update-portfolio.yml` runs daily at 13:23 UTC or via manual dispatch on the default branch. It tests and updates the generated profile files using only Python's standard library, then commits changed files with the built-in token and job-scoped `contents: write`. It never bypasses branch protection or force-pushes. Failures leave the last committed project showcase available.

Check the first live refresh and public profile after deployment. The RSS endpoint was not accessible from the authoring environment; the seven seed project pages were verified. GitHub's actual picture media-query handling and animation should be checked on the public profile in light/dark themes and narrow viewports. The SVGs contain no external references or scripts.
