# Public organization profile maintenance

GitHub renders `profile/README.md` from the default branch of this public repository. The root README is independent.

## Authored inputs

- `scripts/build_profile_assets.py` controls the company copy, capabilities, principles, banner, and shared SVG styling. All four layouts and the expanded text share the same content definitions.
- `scripts/lakeshore.py` draws the fictional town at sunset. Keep the lake, sky and building details deterministic so repeated builds have the same digest.
- `scripts/portfolio_svg.py` controls project layout and animation. Project dates use the company's Wisconsin time zone so the shown dates match the portfolio site.
- `scripts/update_portfolio.py` validates and normalizes the RSS feed, prepares display copy, and updates the generated files.
- `profile/assets/logo.png` is the existing [company lockup](https://geekpowered.com/wp-content/uploads/2025/07/Geek-Vertical-Lockup-Contrast.png). `assets-source/technologies.json` supplies the technology marks. Marks come from [Simple Icons](https://github.com/simple-icons/simple-icons/tree/develop/icons), with WooCommerce and Docker from [Devicon](https://github.com/devicons/devicon/tree/master/icons). The Devicon MIT notice is in `assets-source/devicon-LICENSE.txt`.
- `assets-source/portfolio-headlines.json` and `assets-source/portfolio-summaries.json` provide the short headlines and project summaries keyed by URL. New entries fall back to the feed title and public excerpt. The newspaper story opens the rotation while its URL remains in the feed. The list of links always uses original titles, newest first.

The capability wording reflects the [public services and case studies](https://geekpowered.com/portfolio/) and reviewed implementation evidence. Agent orchestration and MCP tool extensions support the AI examples. Application manifests and source support PHP and Vue, infrastructure documentation supports Linux and Proxmox, and product catalog and inventory sync work supports SQL and API integration. Authorization, regression testing, restore validation, keyboard access, and protocol integrations informed the principle statements.

## Generated outputs

The generator replaces the block between the portfolio markers in `profile/README.md`, builds the four responsive `profile*.svg` files under `profile/assets/`, and records normalized feed data in `assets-source/portfolio.json`. Edit the authored inputs to change the appearance or copy.

The generated SVG filenames include a digest of their contents. This gives each update a new URL on the public profile, where GitHub rewrites relative image links. The generator removes older generated variants after updating the README. The picture sources select an artboard using the browser viewport. GitHub’s page padding and organization sidebar reduce the space available to the README.

| Viewport | SVG width | Layout |
| --- | ---: | --- |
| Up to 359 px | 240 | Stacked cover, project count, short phrases in a single column |
| 360–480 px | 300 | Stacked cover, progress line and slightly longer text lines |
| 481–1000 px | 500 | Landscape cover with a single column for engineering disciplines |
| Above 1000 px | 800 | Landscape cover, illustrated case studies and paired columns for disciplines and outcomes |

The skyline puts Geek Powered in a Wisconsin setting. On phones the town sits below the logo and headline. A published project comes first so readers encounter evidence before the list of tools. Each discipline pairs a concrete outcome with the technologies behind it. The moving strip of marks closes that section. The cover stays dark for the white logo, while the body follows the host color scheme.

The native **Practices and standards** disclosure retains four Security and four Reliability practices. WCAG 2.2 AA, OWASP ASVS and NIST SSDF are proposed project targets. Accessibility work, OAuth 2.0 / OIDC and MCP are implementation experience. OpenAPI 3.1 and JSON Schema are planned. Keep these distinctions intact and avoid claims of certification.

Both animations move left to right. Reduced motion leaves a representative set of marks and the first project visible. The count indicates position, with a progress line when space permits. GitHub displays the SVG as an image, so the real links and keyboard-accessible disclosures live in the README. The project list retains full titles even when the graphic shortens a future feed item. New projects without a custom illustration use a document icon on desktop.

For visual checks, measure the actual README column in both themes at 320, 375, 768 and 1280 px viewport widths, plus either side of each breakpoint. Check every project, the loop reset, and the static first frame with reduced motion enabled in the browser. Verify all three disclosures with the keyboard. A generator test cannot establish visual quality.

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
