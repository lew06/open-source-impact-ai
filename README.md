# Open Source Impact AI

**[Launch the free dashboard](https://lew06.github.io/open-source-impact-ai/)** · [Report an issue](https://github.com/lew06/open-source-impact-ai/issues)

An MIT-licensed evidence explorer for open-source maintainers, researchers and funding organisations. It brings together public software adoption and maintenance signals, so projects can explain their ecosystem value without equating popularity with impact.

## Try it

1. Open the dashboard and enter any public GitHub repository (owner/name or URL).
2. Optionally select npm or PyPI and enter the package you have verified belongs to that repository. Try the React example to see the workflow.
3. Review the collected evidence and its limits. Add documented use cases, alternatives or unmet needs.
4. Export Markdown or JSON, print the report, or copy an evidence-grounded AI analysis prompt into your preferred assistant.

No account, server, API key or paid subscription is needed. No AI model is automatically called. API requests go directly from your browser to public providers; qualitative notes remain local until exported or copied.

## What the dashboard measures

| Signal | Source | Interpretation |
|---|---|---|
| Stars, forks, watchers, open issues/PRs, last push and licence | [GitHub REST API](https://docs.github.com/en/rest/repos/repos) | Interest and maintenance signals, not verified adoption |
| Recent commits and linked commit authors | [GitHub commits endpoint](https://docs.github.com/en/rest/commits/commits) | Last 90 days, default branch, capped at 300 records; incomplete counts marked |
| Monthly download counts | [npm](https://api.npmjs.org/) and [PyPI Stats](https://pypistats.org/api/) | Download events, not unique users |
| Direct and indirect dependent counts | [deps.dev API](https://docs.deps.dev/api/v3alpha/) | Indexed packages for the detected default version, not all downstream repositories |
| Ecosystem gap and real-world use | User-supplied evidence | Qualitative context, explicitly unverified until checked |

Unavailable data is labelled rather than counted as zero. Package integrations are best-effort: provider availability, browser CORS restrictions, rate limits and data coverage may affect results. No overall impact score is produced. Do not attribute another project's metrics to your own work.

## Python command-line tool

For GitHub-only analysis in a terminal, use Python 3.10 or later and internet access. No third-party dependencies.

```bash
git clone https://github.com/lew06/open-source-impact-ai.git
cd open-source-impact-ai
python impact.py numpy/numpy --days 30
python impact.py numpy/numpy --json > report.json
python -m unittest -v test_impact
```

The dashboard is a standalone HTML/CSS/JavaScript file. To run locally, use `python -m http.server 8000` from the repository and visit http://localhost:8000. The five Python regression tests cover repository parsing, normal results, pagination, missing activity data and empty repositories.

## Development roadmap

- [x] Python GitHub metrics prototype and text/JSON reports.
- [x] Browser-based evidence dashboard and report export.
- [x] Connect npm/PyPI download and deps.dev dependency lookup endpoints with missing-data handling.
- [x] Evidence-grounded AI prompt export and manual qualitative notes.
- [x] Publish via GitHub Pages and provide Python regression tests.
- [ ] Verify external API coverage across more projects and add browser integration tests.
- [ ] Add release-history trends, package-to-repo verification and dependency examples.
- [ ] Gather genuine maintainer feedback, improve accessibility and compare similar projects.
- [ ] Evaluate optional AI-backed synthesis with transparent citations and safeguards.

## Contributing

Feedback and pull requests are welcome. Start by opening an issue with the repository/package you tested, expected behaviour, actual behaviour and steps to reproduce. For metric changes, include a source link and explain coverage limitations. Run the Python tests before proposing changes to the CLI. Do not include API keys, private data or unverifiable impact claims.

## Status and licence

Early public prototype, not an established adoption or funding record. The dashboard and CLI are free to use. MIT licence: [LICENSE](LICENSE).
