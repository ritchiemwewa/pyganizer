# Usage

## Library usage

```python
from pyganizer import Pyganizer
```

### Search issues

```python
# Search across all public trackers (default)
with Pyganizer() as client:
    result = client.search("status:open component:Blink", per_page=10)

    print(f"{result.total_count} total matches")
    for issue in result.issues:
        print(f"#{issue.id} [{issue.status.name}] {issue.title}")

    # Pagination
    if result.has_more:
        page2 = client.next_page(result)
        for issue in page2.issues:
            print(f"#{issue.id} [{issue.status.name}] {issue.title}")
```

```python
# Search only within the Chromium tracker
with Pyganizer(trackers=["chromium"]) as client:
    result = client.search("status:open component:Blink")
```

```python
# Search across Chromium and Fuchsia trackers
with Pyganizer(trackers=["chromium", "fuchsia"]) as client:
    result = client.search("status:open")
```

### Get a single issue

```python
with Pyganizer() as client:
    issue = client.issue(40060244)

    print(issue.title)
    print(issue.url)  # https://issuetracker.google.com/issues/40060244
    print(issue.body)  # Description
    print(issue.status.name)  # e.g. "FIXED"
    print(issue.priority.name)  # e.g. "P2"
    print(issue.severity.name)  # e.g. "S2" (may differ from priority)
    print(issue.os)  # e.g. ["Linux", "Mac", "Windows"]
    print(issue.cve)  # e.g. ["CVE-2024-1234"]
    print(issue.found_in)  # e.g. ["CP21.260116.011.A1"]
    print(issue.in_prod)  # True or None
    print(issue.collaborators)  # e.g. ["user@example.com"]
    print(issue.duplicate_issue_ids)  # e.g. [12345, 67890]
    print(issue.blocking_issue_ids)  # e.g. [11111]
    print(issue.views_24h, issue.views_7d, issue.views_30d)  # e.g. 5, 20, 100
```

### Batch get issues

```python
with Pyganizer() as client:
    issues = client.issues([40060244, 485912774, 486077869])

    for issue in issues:
        print(f"#{issue.id} - {issue.title}")
```

### Get comments

```python
with Pyganizer() as client:
    result = client.comments(486077869)

    for comment in result.comments:
        print(f"#{comment.comment_number} by {comment.author}")
        print(comment.body)
```

### Get updates

Updates include both comments and field changes (status changes, priority changes, etc.):

```python
with Pyganizer() as client:
    result = client.issue_updates(486077869)

    print(f"{result.total_count} total updates")

    # Fetch the next page of updates
    if result.has_more:
        page2 = client.issue_updates(
            issue_id=486077869, page_token=result.next_page_token
        )

    # Just the comments, in chronological order
    for comment in result.comments:
        print(f"#{comment.comment_number}: {comment.body[:80]}")

    # All updates (newest first), including field changes
    for update in result.updates:
        if update.field_changes:
            changed = ", ".join(fc.field for fc in update.field_changes)
            print(f"  Fields changed: {changed}")
        if update.comment:
            print(f"  Comment: {update.comment.body[:80]}")
```

### Work with result data

Issues, comments, and updates are dataclasses. Collections are Python lists.
Use `dataclasses.asdict()` to turn an individual record into a dictionary.

```python
from dataclasses import asdict

with Pyganizer() as client:
    issue = client.issue(issue_id=40060244)
    data = asdict(obj=issue)
```

## CLI usage

Install with `pip install 'pyganizer[cli]'`, then run `pyganizer <command>`.

### Search

```bash
# Search across all public trackers (default)
pyganizer search "status:open"

# Combined filters
pyganizer search "status:open component:Blink"

# Results per page (choices: 25, 50, 100, 250)
pyganizer search "type:bug" -p 100

# Fetch a total of 200 results, paginating as needed
pyganizer search "status:open" -l 200
```

### Tracker selection

By default, pyganizer searches across all public trackers on issuetracker.google.com. Use `-t/--tracker` to narrow to
one or more specific trackers (repeat `-t` for multiple):

```bash
# Search only Chromium issues
pyganizer search "status:open" -t chromium

# Search only Fuchsia issues
pyganizer search "status:open" -t fuchsia

# Search across Chromium and Fuchsia
pyganizer search "status:open" -t chromium -t fuchsia

# Search ANGLE and Skia issues
pyganizer search "status:open" -t angle -t skia
```

To list all available trackers and their IDs:

```bash
pyganizer trackers
```

### Issue

```bash
pyganizer issue 486077869
```

### Issues (batch)

```bash
pyganizer issues 40060244 485912774 486077869
```

### Comments

```bash
pyganizer comments 486077869
```

### Export

Use `-e/--export` with `search`, `issue`, `issues`, or `comments` to write
JSON, NDJSON, Parquet, Avro, or Feather files. Repeat the flag to write
multiple formats. Files have timestamped names in the current directory.

```bash
pyganizer search "status:open" -l 50 -e ndjson -e parquet
pyganizer issue 486077869 --export json
```

JSON exports contain an array of records, including single-issue exports.
The `custom_fields` column contains JSON text.

### Timeout

Use `--timeout` to set the HTTP request timeout in seconds (default: 30):

```bash
pyganizer --timeout 60 search "status:open"
```
