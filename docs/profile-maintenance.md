# Public organization profile maintenance

The public GitHub organization renders `profile/README.md` from the public
`.github` repository. The existing root README is not replaced.

## Assets

- `profile/assets/logo.png`: public company website contrast lockup,
  [source](https://geekpowered.com/wp-content/uploads/2025/07/Geek-Vertical-Lockup-Contrast.png).
- `header.svg`: embeds that logo as data, uses its orange (#F05423) and neutral
  colors, and animates the four tagline words once in three seconds. All words
  are readable even if the viewer does not support animation.
- Local capability grid, labeled technology strip and contact banner: no external image services. Each has a narrow-screen variant.
- `latest-project.svg` and `latest-project-mobile.svg`: generated from public project title, publication date, and the published RSS excerpt (when available). The initial card uses a manually verified technical summary. For future projects, keep the portfolio excerpt technical and concise in the CMS.

## Refresh procedure

Run from the repository root:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/update_portfolio.py
git diff -- profile/README.md profile/assets/latest-project.svg profile/assets/latest-project-mobile.svg
```

Source: [Portfolio Projects category](https://geekpowered.com/category/portfolio-projects/).
The generator expects the standard WordPress category-only
[RSS endpoint](https://geekpowered.com/category/portfolio-projects/feed/).
It selects the newest publication date and updates both SVG variants and the destination link. It uses Python's standard library only, does not need
credentials, and rejects unexpected feeds, unsafe links, malformed metadata,
oversized documents, and external redirects. A failed refresh does not publish
changes; unchanged content produces no commit.

For offline testing:
```sh
python3 scripts/update_portfolio.py --fixture tests/portfolio.xml
```

The fixture is a manually reconstructed sample (not downloaded RSS). This
command resets the three generated files to that sample. Do not run it against
the live profile unless you intend to restore the sample.

## GitHub Actions

`update-portfolio.yml` runs daily at 13:23 UTC or manually on the default
branch. It commits only changed generated files using the built-in workflow
token, with job-scoped `contents: write`. It does not run on pull requests,
force-push, or bypass external policy. If direct updates are prohibited by
branch protection or an organization policy, allow the narrowly scoped workflow
through the approved policy or adapt it to submit a reviewed PR; do not weaken
branch protection simply for this card.

After merging, manually dispatch the workflow and check the first live
refresh. Check that the new card and its link render from the public
organization page, in both light and dark themes. If refreshes fail, the last
committed card stays visible. Scheduled runs in public repositories can be
disabled by GitHub after extended inactivity; re-enable the workflow if needed.

The RSS endpoint could not be fetched from the authoring environment due to
network access restrictions. The category archive and initial project were
verified from the public website; first live refresh is a required deployment
check.
