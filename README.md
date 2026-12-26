# Open Source Impact AI

An open-source project to help developers, maintainers and funding organisations understand the reach and ecosystem impact of software projects using public data and AI-assisted analysis.

## Why this project?

Popularity alone is not a reliable measure of impact. A small library may be essential infrastructure for many other projects. This tool aims to surface those dependencies and identify valuable but overlooked open-source work.

## Quick start

The first Python prototype is available in [impact.py](impact.py). It requires Python 3.10 or later and internet access; no packages or API key are required. From a terminal, run:

```bash
git clone https://github.com/lew06/open-source-impact-ai.git
cd open-source-impact-ai
python impact.py numpy/numpy
```

Replace the repository name with any public GitHub repository, or use its HTTPS URL. Add `--days 30` for a different activity window or `--json` for structured output.

The report includes stars, forks, watchers, open issues and pull requests, last push, licence, recent default-branch commits and linked commit authors. It includes source URLs, limitations and rule-based observations. Activity collection is capped at 300 commits; incomplete counts are labelled. Public GitHub API rate limits apply.

## Development roadmap

- [x] Build a Python prototype for collecting public GitHub repository metrics.
- [ ] Add package registry statistics (PyPI and npm download trends).
- [ ] Explore dependency data sources and coverage limitations.
- [ ] Develop AI-assisted summaries and ecosystem comparisons.
- [ ] Create an interactive dashboard and exportable reports.
- [ ] Add automated tests, documentation and contribution guidelines.

## Responsible analysis

AI-generated findings will be checked against primary sources. Download counts are not unique users, and missing dependency data should not be treated as zero. Stars and forks do not establish actual usage. API keys must be kept out of source control.

## Project status

Early prototype: GitHub data collection and text/JSON reporting are implemented. Downloads, downstream dependencies, ecosystem research, AI integration and a dashboard are planned, not yet implemented. The current prototype does not generate an overall impact score.

## Licence

MIT. See [LICENSE](LICENSE).
