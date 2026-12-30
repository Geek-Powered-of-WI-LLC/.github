# Maintaining the GitHub organization profile

GitHub displays `profile/README.md` from the default branch. Test changes on a review branch and keep the live overview unchanged until approval.

## Where to edit

- Edit the introduction, three stories, operating practices and footer directly in `profile/README.md`. Leave the paired BANNER, TOOLS and PORTFOLIO comments intact. Only the areas between each pair are regenerated.
- `assets-source/board.svg` contains the circuit traces and chip packaging. `scripts/build_profile_assets.py` places the [existing company logo](https://geekpowered.com/wp-content/uploads/2025/07/Geek-Vertical-Lockup-Contrast.png) and technology marks. The marks in `assets-source/technologies.json` come from [Simple Icons](https://github.com/simple-icons/simple-icons/tree/develop/icons) and [Devicon](https://github.com/devicons/devicon/tree/master/icons). Keep the Devicon license in the source directory.
- Edit the four equipment drawings and theme colors in `assets-source/equipment.svg`. The AREAS list in `scripts/build_profile_assets.py` supplies the titles, tool examples and text alternative. The grid uses four columns where space permits. GitHub adds an organization sidebar at 768px, so a narrow two-column layout appears again there.
- Keep the three featured links in the README between the TOOLS and PORTFOLIO blocks. The generator omits those URLs from More projects. It keeps the authored stories in place as they age out of the feed.
- Keep project targets, planned standards and implementation experience distinct. The profile makes no certification claim.

## Review

Use the organization overview column for visual review. The file viewer gives the README a different width. Check the banner, readable tool captions, story links and both disclosures in light and dark themes. Inspect the smallest phone size, the desktop layout and both sides of the breakpoints in BOARD_SOURCES and TOOLS_SOURCES. Tab to each disclosure and toggle it with Enter or Space.

The generator embeds the artwork in static SVG files and includes a hash in each filename to prevent stale GitHub image caches. Feed changes alone leave those filenames untouched. Commit generated files, including removal of obsolete variants, with their sources.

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
