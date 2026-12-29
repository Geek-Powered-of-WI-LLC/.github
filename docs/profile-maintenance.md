# Public organization profile maintenance

GitHub renders `profile/README.md` from the default branch of this public repository. The root README is independent.

## Authored inputs

- `scripts/build_profile_assets.py` controls the company copy, capabilities, principles, banner, and shared SVG styling. Both graphics and the expanded text use the same company copy.
- `scripts/portfolio_svg.py` controls project layout and animation. Project dates use the company's Wisconsin time zone so the shown dates match the portfolio site.
- `scripts/update_portfolio.py` validates and normalizes the RSS feed, prepares display copy, and updates the generated files.
- `profile/assets/logo.png` is the existing [company lockup](https://geekpowered.com/wp-content/uploads/2025/07/Geek-Vertical-Lockup-Contrast.png). `assets-source/technologies.json` supplies the tile labels and marks. Marks come from [Simple Icons](https://github.com/simple-icons/simple-icons/tree/develop/icons), with WooCommerce and Docker from [Devicon](https://github.com/devicons/devicon/tree/master/icons). The Devicon MIT notice is in `assets-source/devicon-LICENSE.txt`.
- `assets-source/portfolio-summaries.json` supplies short, reviewed display summaries keyed by project URL. The generator uses the public excerpt for any project without a summary. Feed membership, URLs, titles, and dates drive both the project rotation and link list.

The capability wording reflects the [public services and case studies](https://geekpowered.com/portfolio/) and reviewed implementation evidence. Agent orchestration and MCP tool extensions support the AI examples. Application manifests and source support PHP and Vue, infrastructure documentation supports Linux and Proxmox, and product catalog and inventory sync work supports SQL and API integration. Authorization, regression testing, restore validation, keyboard access, and protocol integrations informed the principle statements.

## Generated outputs

The generator replaces the block between the portfolio markers in `profile/README.md`, builds the desktop and mobile `profile*.svg` files under `profile/assets/`, and records normalized feed data in `assets-source/portfolio.json`. Edit the authored inputs to change the appearance or copy.

The generated SVG filenames include a digest of their contents. This gives each update a new URL on the public profile, where GitHub rewrites relative image links. The generator removes older generated variants after updating the README. It uses the mobile graphic at viewport widths up to 600px. Both self-contained images provide left-to-right tile and portfolio animations and honor reduced motion. The desktop graphic uses two capability columns. The mobile graphic stacks the capabilities and reflows the project text. The project count and progress line stay still during transitions. The text profile and project descriptions appear in expandable sections below the image alongside ordinary links.

## Refresh and verification

```sh
# Rebuild from the last successful portfolio snapshot.
python3 scripts/update_portfolio.py --offline

# Check generated files without writing.
python3 scripts/update_portfolio.py --check

# Run the tests.
python3 -m unittest discover -s tests -v

# Refresh from the published site.
python3 scripts/update_portfolio.py
```

The [portfolio category RSS feed](https://geekpowered.com/category/portfolio-projects/feed/) supplies up to 30 distinct entries, newest first. The feed may publish fewer. The generator rejects unexpected content before writing files. The `--fixture tests/portfolio.xml` flag uses a seven-project test sample and replaces the live snapshot, so use it in an isolated checkout.

[Refresh public profile portfolio](https://github.com/Geek-Powered-of-WI-LLC/.github/actions/workflows/update-portfolio.yml) runs at 13:23 UTC daily and supports manual dispatch on the default branch. It runs the tests, fetches the feed, and commits the generated files only when their content changes. The workflow uses the design sources on the default branch. After publishing a design update, check the workflow result and open the [public overview](https://github.com/Geek-Powered-of-WI-LLC) at desktop and mobile widths.
