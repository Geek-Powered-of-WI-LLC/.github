# Maintaining the GitHub profile

Edit [profile/README.md](../profile/README.md) directly. The introduction, three project stories, engineering notes and contact links are ordinary GitHub content. The generator owns only the two marked regions.

- **BANNER** contains a responsive picture of the Wisconsin ridge and the [company logo](https://geekpowered.com/wp-content/uploads/2025/07/Geek-Vertical-Lockup-Contrast.png). Edit [the original SVG template](../assets-source/ridge.svg) for the artwork and [the framing settings](../scripts/build_profile_assets.py) for the three crops. Each image has a content-based filename so GitHub can cache it across feed updates.
- **PORTFOLIO** lists additional work from the [published RSS feed](https://geekpowered.com/category/portfolio-projects/feed/), newest first. Keep featured links in the body between the banner and the project list. Use the same double-quoted HTML links as the existing stories, including the trailing slash. A story stays in the body if it ages out of the feed. Check the three links when changing the copy.

## Preview a change

Run these from the repository root with Python 3 and the system time zone database.

```sh
python3 scripts/update_portfolio.py --offline
python3 scripts/update_portfolio.py --check
python3 -m unittest discover -s tests -v
```

The offline command reads the most recent normalized feed in `assets-source/portfolio.json`. The check only reports stale files. The test fixture is a separate sample. Using `--fixture` for a rebuild replaces the saved feed, so use an isolated checkout for that.

Review the README in both themes at desktop and phone sizes. Check the image crops at 480/481 and 1000/1001 px, open More projects with the keyboard, and follow each link. The banner is decorative apart from the name. Keep all copy, project links and contact information in the README itself.

## Feed updates

[Refresh public profile portfolio](../.github/workflows/update-portfolio.yml) runs at 13:23 UTC daily on the default branch. It tests and runs `python3 scripts/update_portfolio.py` to fetch up to 30 distinct projects. Invalid feeds or malformed markers stop the refresh before any files change. Publication months use Wisconsin time. The workflow commits the snapshot and any generated changes. A normal refresh leaves the banner files untouched.
