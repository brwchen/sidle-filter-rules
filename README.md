# Sidle filter rules

Automatically converted [EasyList](https://easylist.to/) and EasyPrivacy rules in WebKit
content-rule-list format, built daily by GitHub Actions for the Sidle browser.
This repository holds public rule data and tooling only.

- Latest manifest: `https://github.com/brwchen/sidle-filter-rules/releases/latest/download/manifest.json`
- Latest rules: `https://github.com/brwchen/sidle-filter-rules/releases/latest/download/rules.json`

`manifest.json` lists the version, rule count, size, SHA-256 of `rules.json` and the upstream
list versions. A release is published only after the converter tests, selector validation and a
WebKit compile all succeed; the previous release stays in place when any step fails.

Rules that WebKit cannot express exactly (for example mixed positive and negative domain
restrictions, regex alternation, scriptlets) are skipped, never widened. `report.json` counts
them by reason. Passing compilation does not prove every rule behaves identically to a desktop
blocker.

See `NOTICE.md` for licenses and attribution.
