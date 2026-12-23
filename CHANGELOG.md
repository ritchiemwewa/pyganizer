# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-12-23

### Changed

- `-e/--export` writes files to `~/pyganizer` instead of the current directory.
- Export filenames use a Unix timestamp, such as `pyganizer-1798020000.json`.

## [0.1.8] - 2026-12-22

### Fixed

- Source distributions use the pax tar format instead of GNU-style tar headers,
  which PyPI will stop accepting.

### Changed
- Updated docs link in README

## [0.1.7] - 2026-12-21

### Fixed

- Update checkout, Python setup, and artifact actions to use Node.js 24.

### Changed

- Docs now point to the new domain ritchiemwewa.com

## [0.1.6] - 2026-12-20

### Added

- Changelog page on the documentation site.

### Changed

- GitHub releases run in a separate workflow after a successful PyPI publish
  and attach the same built packages.
- Documentation includes the source API reference, API audit, and changelog
  directly, replacing symlinks and copied text.
- API documentation pages are named `api_reference` and `api_audit`.
- Changelog identifiers now use backticks (intead of underscores) for inline code.

### Fixed

- Preserve backticks and shell expressions in GitHub release notes.

## [0.1.0] - 2026-12-18

### Added

- Install the CLI and its Polars and Rich dependencies with `pyganizer[cli]`.
  The base install requires only HTTPX.
- `issue_updates()` accepts `per_page` and `page_token` for pagination.

### Changed

- Align the library and CLI with Bugpipe 4.0.0 under the Pyganizer name.
- Models use plain dataclasses and collections use Python lists.
- Polars renders CLI tables and exports JSON, NDJSON, Parquet, Avro, and Feather.
- Startup logs omit command-line option values.

### Fixed

- CLI connection failures and failed health checks return a nonzero exit status.
- Search rejects negative `--limit` values.

## [3.1.0] - 2026-09-28

### Added

- `--no-pager` prints results straight to the terminal instead of paging them.
- `-r/--raw` also applies to `issue`, `issues`, and `comments`.

### Changed

- `issue` prints as a two-column table, one row per field. `comments` prints
  as a table.
- Empty values show as a dimmed `-` in tables.

## [3.0.0] - 2026-09-27

### Added

- `-p/--proxy URL` routes every request through a proxy. Without it, the
  `HTTP_PROXY` and `HTTPS_PROXY` environment variables are honoured. The
  library takes the same value as `Bugpipe(proxy=...)`.
- `-r/--raw` prints `search` and `issues` results as their dataclasses instead
  of a table.
- `trackers` prints as a table.
- The startup line lists the options you set to something other than their
  default.

### Changed

- Renamed the project to Bugpipe. This will apply everywhere.
- The library is synchronous. Use `with Bugpipe() as client:` and call methods
  directly; there is no `async` or `await`.
- `-t/--tracker` belongs to `search` and goes after the query:
  `bugpipe search "status:open" -t chromium`. It takes the slugs listed by
  `bugpipe trackers` (`chromium`, not `Chromium`).
- `-e/--export` belongs to `search`, `issue`, `issues`, and `comments`, and
  goes after the command.
- `--timeout` has the short form `-t`.

### Removed

- `--debug`.

### Fixed

- `-t/--tracker` returned a 400 error for every value. The tracker names the
  flag accepted were not what the tracker expected.


## [2.3.0] - 2026-09-24

### Changed

- `search` and `issues` print their results as a table.

## [2.2.0] - 2026-09-22

### Added

- Documentation site on Read the Docs
- Tests for custom field parsing, view counts, and the update checker.

### Changed

- The CLI installs with the library. The `cli` extra is gone and `rich` is a
  core dependency.
- `FINDINGS.md` is now `AUDIT.md`, rewritten with a tested/untested status for
  each recorded endpoint.

## [2.1.1] - 2026-08-05

### Added

- `CONTRIBUTING.md`, covering formatting, docstrings, the API reference, and
  how to pick a version for your own changelog entry.

### Changed

- Tests now run on every pull request, not only on the nightly schedule.
- CI runs Python 3.13 and 3.14, matching the `requires-python` floor.
- A new push to a pull request cancels the run still going for the old commit.
- Formatted `parser.py` and `test_parser.py` with black.

### Removed

- Python 3.11 and 3.12 from the CI matrix.

## [2.1.0] - 2026-08-05
### Added
- an `Attachment` model for issue update attachments
- `AttachmentRestriction` values for no restriction, restricted, and restricted+
- regression coverage for deleted and restricted attachments
- support deleted attachments with a nullable file size

## [2.0.0] - 2026-07-26

### Added

- `to_dict()`, `to_json()`, and `to_csv()` on every model, and on the list a
  read hands back: `issue.to_json("issue.json")`, `issues.to_csv("issues.csv")`.
  Each write returns the path and makes missing parent directories.

### Changed

- Results now print as their dataclasses through the pager, every field the
  tracker sent, rather than as a table of chosen columns. Enums read as their
  names (`FIXED`, `P1`) and timestamps in ISO form.
- `-e/--export` writes every field, and is handled by the models themselves.

### Removed

- `-f/--fields` and `-F/--all-fields`: all fields are shown, so there are no
  extra ones to ask for.
- HTML export: `-e/--export` takes `csv` and `json`.

## [1.10.0] - 2026-06-16

### Added

- `Comment.created_at`: a comment's original post time.

### Changed

- Require at least Python 3.13 or later
- Comment dates now display in your local timezone and locale.

### Fixed

- `Comment.is_edited` now detects author self-edits.

### Removed

- GTK GUI
- `--pager` option: output will be pages by default

## [1.9.0] - 2026-06-01

### Added

- `-p/--pager`: page rendered issues and comments through the system pager
  (e.g. `less -R`). Only engages on a TTY; otherwise it prints a notice and
  shows the output unpaged.
- **GTK4 GUI**: new desktop frontend at `buganize.gui`. Search the Issue
  Tracker from a native window with reorderable columns, per-page navigation,
  per-tracker icons, and right-click export to JSON, CSV, or HTML. Launch with
  `python -m buganize.gui` or use the `gui.sh` helper on Nix.
- **Per-tracker icons**: each tracker now ships with its branded SVG, shown
  next to the name in the GUI tracker selector and on the window header.
- **Desktop entry installer**: `python -m buganize.gui --install-desktop`
  drops a `.desktop` file plus icon symlink into `~/.local/share/` so the app
  shows up in your launcher.
- **TRACKERS slug field**: each entry now carries an explicit `slug`
  (URL-safe identifier) alongside the display `name`, so e.g.
  `{"id": 157, "slug": "chromium", "name": "Chromium",
  "url": "https://issues.chromium.org"}`.
- **Helper scripts**: `cli.sh` and `gui.sh` for one-shot launches inside
  the project's `nix-shell`.
- Sphinx-style docstrings across the public and internal surface of
  `buganize.api` and `buganize.gui`.

### Changed

- `TRACKERS` entries gained a `slug` key and the existing `name` key is now
  the human-readable display name. Code passing tracker slugs (e.g.
  `"chromium"`) to `Buganize(trackers=...)` keeps working, the lookup
  resolves slugs to IDs. Code reading `tracker["name"]` now receives the
  display name (`"Chromium"`) rather than the slug.
- `shell.nix` extended with the GTK4 runtime, `gtk4`, `libadwaita`,
  `pygobject3`, `gobject-introspection`, `gdk-pixbuf`, `cairo`,
  `pkg-config`.

## [1.8.0] - 2026-05-15

### Added

- `Issue.last_activity_at`: timestamp of the last substantive update (comment or
  meaningful field change), excluding the automated metadata churn that bumps
  `modified_at`. Available as the `last_activity` CLI field.
- `Comment.last_editor` and `Comment.is_edited`: last person to edit a comment,
  and whether it was edited since posting.
- `buganize echo`: standalone command that pings the backend and prints
  `✔ echo: yes` when reachable and healthy or `✘ echo: no` when unreachable
  or erroring.

### Changed

- `Buganize.is_healthy()` replaced by `Buganize.echo()`, which returns the raw
  backend response (`"yes"` when healthy, `"no"` when unreachable) instead of a
  bool.
- The implicit pre-flight health check that ran before every command has been
  removed; use `buganize echo` to check connectivity.
- Minor changes

## [1.7.1] - 2026-04-11

### Added

- Dockerfile

### Changed

- Renamed `output_handler.py` to `output.py`
- Append `Output` to all classes of `output.py` for clarity
- Seaparate installation docs from main README file

## [1.7.0] - 2026-04-01

### Added

- **HTML export**: `buganize search … -e html` writes a styled HTML table with a row index column

### Changed

- **Feature-gated CLI**: `rich` is no longer a core dependency. Install the CLI with `pip install buganize[cli]`;

## [1.6.0] - 2026-03-28

### Added

- `Buganize.is_healthy()`: checks if the Buganizer backend is reachable via `/action/yes`
- Health check runs automatically in the CLI before each command
- `CommentsResult` dataclass with `comments`, `total_count`, `next_page_token`, and `has_more`
- API reference now documents the `/listComments` endpoint, `/action/yes` health check, and the extended `/updates`
  request format with sort order

### Changed

- `Buganize.comments()` now uses the dedicated `/listComments` endpoint instead of filtering `/updates`
- `Buganize.comments()` returns `CommentsResult` instead of `list[Comment]`, with support for sort order ("ASC"/"DESC"),
  page size (max 500), and pagination
- Updated API reference: new endpoints, response shapes, and corrected limitations

### Fixed

- `Buganize.issue()` now returns the issue body/description by passing `detail_level=2` to the `getIssue` endpoint.
  Previously the body was always `None` because the flag was set to `1`
- Removed deprecation warning from `Buganize.issue()`, as it's now fully functional and the preferred way to fetch a
  single issue

## [1.5.4] - 2026-03-25

### Fixed

- Failing test

### Changed

- Added doc strings to tests
- Added type hints to tests
- Properly handle potentially private issues

## [1.5.3] - 2026-03-12

### Added

- Nix shell support (`shell.nix`)

### Fixed

- Failing tests

## [1.5.2] - 2026-03-09

### Fixed

- Possible logical bug in api/parser.py

## [1.5.1] - 2026-03-08

### Fixed

- Failing tests

## [1.5.0] - 2026-03-03

### Changed

- Rename 'output' module to 'output_handler'
- Replace 't.Optional[X]' / 't.Union[X, Y]' with PEP 604 'X | None' / 'X | Y' syntax across the codebase
- Drop 'from __future__ import annotations' in favour of native union types
- Migrate tests from deprecated 'Buganize.issue()' to 'Buganize.issues()'

### Added

- Scheduled tests CI workflow (runs daily at 12:00 AM CAT)

## [1.4.0] - 2026-02-27

### Changed

- Update checker now uses async 'httpx.AsyncClient' instead of synchronous 'requests.get'

### Removed

- Dropped 'update-checker' external dependency in favour of a built-in async update checker module

## [1.3.0] - 2026-02-25

### Changed

- '-f/--fields', '-e/--export', and '-F/--all-fields' are now global options instead of per-subcommand, and
  '-f'/'-e' are repeatable (e.g. '-f owner -f cve -e csv -e json')

## [1.2.0] - 2026-02-25

### Added

- **Multi-tracker search**: '-t/--tracker' is now repeatable (e.g.
  'buganize -t chromium -t fuchsia search "status:open"')
- 'Buganize(trackers=["chromium", "fuchsia"])' library API for multi-tracker queries
- **Issue body/description**: 'Issue.body' field parsed from 'TOP[43][0]' in batch/detail responses

### Changed

- 'Buganize(tracker=...)' renamed to 'Buganize(trackers=...)': now accepts a list
- 'currentTrackerId' query parameter commented out on single-issue and updates endpoints (issue ID alone resolves
  correctly)

### Deprecated

- 'Buganize.issue()': does not return the issue body. Use 'Buganize.issues([id])[0]' instead

## [1.3.0] - 2026-02-25

### Changed

- '-f/--fields', '-e/--export', and '-F/--all-fields' are now global options instead of per-subcommand, and
  '-f'/'-e' are repeatable (e.g. '-f owner -f cve -e csv -e json')

## [1.1.2] - 2026-02-24

### Changed

- CI workflow now uses 'gh' CLI for GitHub releases instead of 'softprops/action-gh-release'
- CI checks PyPI for existing versions instead of git tags
- CI consolidated from 3 jobs to a single job

## [1.1.1] - 2026-02-24

### Fixed

- Fix USAGE.md link in README pointing to itself instead of USAGE.md
- Update API docs and project README

## [1.1.0] - 2026-02-24

### Added

- **Severity field**: issues now expose 'severity' (S0–S4), parsed independently from priority
- **Duplicate tracking**: 'duplicate_issue_ids' shows which issues have been marked as duplicates
- **Blocking issues**: 'blocking_issue_ids' sourced from the correct API field
- **Collaborators**: list of collaborator emails on an issue
- **Found-in versions**: 'found_in' shows which builds/versions a bug was discovered in
- **In-production flag**: 'in_prod' indicates whether a bug has been seen in production
- **View counts**: 'views_24h', 'views_7d', 'views_30d' for gauging issue activity
- 14 extra field columns available in CLI output ('severity', 'collaborators', 'found_in', 'in_prod', 'duplicates',
  '24h_views', '7d_views', '30d_views', and more)
- 'buganize trackers' CLI command to list all available trackers and their IDs
- 'USAGE.md': dedicated usage documentation for both the library and CLI
- API reference now documents 14 public trackers and 6 additional endpoints (components, trackers, hotlists,
  relationships)

### Changed

- Severity is shown by default in single-issue detail view
- CLI '--tracker' argument now shows available tracker names in help output
- 'Buganize(tracker_id=...)' renamed to 'Buganize(tracker=...)': accepts both names ('"chromium"') and numeric IDs (
  '"157"')

### Fixed

- 'details[21]' was incorrectly mapped to blocking issues, it is actually duplicate issue IDs
- Blocking issue IDs are now correctly sourced from the top-level array ('TOP[36]')
- View counts corrected from '[1d, 7d, total]' to '[24h, 7d, 30d]'

## [1.0.1] - 2026-02-23

### Changed

- Update API docs, and README.md at root

## [1.0.0] - 2026-02-23

### Changed

- Rebrand from "Chromium Issue Tracker" to "Google Issue Tracker", the client now queries all public trackers by
  default
- Drop 'pandas' dependency, all output uses Rich tables and stdlib 'csv'/'json' for export
- Drop HTML export format, '--export' now accepts 'csv' and 'json' only

### Added

- '-t'/'--tracker' flag to scope queries to a specific tracker by name ('chromium', 'fuchsia') or numeric ID.
  Without it, queries search across all public trackers on the Google Issue Tracker
- 'API.md': reverse-engineered documentation of the issuetracker.google.com API

## [0.2.3] - 2026-02-22

### Changed

- Update package details

### Added

- 'buganise' command to the CLI

## [0.2.2] - 2026-02-22

### Changed

- Moved from 'buganise' to 'buganize', running pip install on either one will install 'buganize' as a library and both
  'buganise' and 'buganize' as cli commands.

### Added

- Randomised user agent on each request

## [0.2.1] - 2026-02-21

### Changed

- Remove img/ dir

## [0.2.0] - 2026-02-21

### Added

- Update checker. Runs once a day

## [0.1.0] - 2026-02-21

### Added

- Async Python client ('Buganize') for the Chromium Issue Tracker
- 'search()' for querying issues with pagination support via 'next_page()'
- 'issue()' for fetching a single issue by ID
- 'issues()' for fetching multiple issues in a single request
- 'issue_updates()' for fetching comments and field changes on an issue
- 'comments()' convenience method for fetching comments in chronological order
- CLI with 'buganize' command (search, issue, issues, comments)
- Export to CSV, JSON, and HTML via '-e'/'--export'
- Extra fields display with '-f'/'--fields' and '-F'/'--all-fields'
- Jupyter notebook examples for search, issues, comments, and export
