# Public organization profile maintenance

GitHub renders `profile/README.md` from the default branch of this public repository. The root README is independent.

## Authored inputs

- `scripts/build_profile_assets.py` controls the company copy, capabilities, principles, banner, and shared SVG styling. All four layouts and the expanded text share the same content definitions.
- `scripts/portfolio_svg.py` controls project layout and animation. Project dates use the company's Wisconsin time zone so the shown dates match the portfolio site.
- `scripts/update_portfolio.py` validates and normalizes the RSS feed, prepares display copy, and updates the generated files.
- `profile/assets/logo.png` is the existing [company lockup](https://geekpowered.com/wp-content/uploads/2025/07/Geek-Vertical-Lockup-Contrast.png). `assets-source/technologies.json` supplies the technology marks. Marks come from [Simple Icons](https://github.com/simple-icons/simple-icons/tree/develop/icons), with WooCommerce and Docker from [Devicon](https://github.com/devicons/devicon/tree/master/icons). The Devicon MIT notice is in `assets-source/devicon-LICENSE.txt`.
- `assets-source/portfolio-summaries.json` supplies short, reviewed display summaries keyed by project URL. The generator uses the public excerpt for any project without a summary. Feed membership, URLs, titles, and dates drive both the project rotation and link list.

The capability wording reflects the [public services and case studies](https://geekpowered.com/portfolio/) and reviewed implementation evidence. Agent orchestration and MCP tool extensions support the AI examples. Application manifests and source support PHP and Vue, infrastructure documentation supports Linux and Proxmox, and product catalog and inventory sync work supports SQL and API integration. Authorization, regression testing, restore validation, keyboard access, and protocol integrations informed the principle statements.

## Generated outputs

The generator replaces the block between the portfolio markers in `profile/README.md`, builds the four responsive `profile*.svg` files under `profile/assets/`, and records normalized feed data in `assets-source/portfolio.json`. Edit the authored inputs to change the appearance or copy.

The generated SVG filenames include a digest of their contents. This gives each update a new URL on the public profile, where GitHub rewrites relative image links. The generator removes older generated variants after updating the README. The picture sources select an artboard using the browser viewport. GitHub’s page padding and organization sidebar reduce the space available to the README.

| Viewport | SVG width | Layout |
| --- | ---: | --- |
| Up to 359 px | 240 | Single service list, stacked practices and a two-line standards heading |
| 360–480 px | 300 | Two service columns and stacked practices |
| 481–1000 px | 500 | Icons beside service copy, tools below each discipline, paired practice lists |
| Above 1000 px | 800 | Four services across, aligned discipline and tool columns, illustrated projects |

The charcoal header protects the white logo in either theme. The animated marks sit below the identity, leaving a clear reading area. The remaining artwork follows the host color scheme. Orange connects the logo to the service illustrations, highlights the AI discipline and marks the current project. Keep group labels and tools separate. The first section describes outcomes, and the stack explains how they are delivered.

Security and Reliability each summarize four practices. Their full names appear in the text profile. WCAG 2.2 AA, OWASP ASVS and NIST SSDF are proposed project targets. Accessibility work, OAuth 2.0 / OIDC and MCP are implementation experience. OpenAPI 3.1 and JSON Schema are planned. Keep these distinctions intact and avoid claims of certification.

Both animations move left to right. Reduced motion leaves a representative set of marks and the first project visible. The count and progress line indicate position. GitHub displays the SVG as an image, so the real links and keyboard-accessible disclosures live in the README. The project list retains full titles even when the graphic shortens a future feed item. New projects without a custom illustration use a document icon on desktop.

For visual checks, measure the actual README column in both themes at 320, 375, 768 and 1280 px viewport widths, plus either side of each breakpoint. Check every project, the loop reset, and the static first frame with reduced motion enabled in the browser. Verify both disclosures with the keyboard. A generator test cannot establish visual quality.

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
