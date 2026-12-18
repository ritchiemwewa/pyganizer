<p align="center">
<img alt="pyGanizer logo" src="https://raw.githubusercontent.com/ritchiemwewa/pyganizer/refs/heads/master/assets/pyganizer.png">
<br>
<br>
Unofficial Python client for the Google Issue Tracking system (Buganizer)
</p>

## Quick Start

Install the library with `pip install pyganizer`, or include the CLI with
`pip install 'pyganizer[cli]'`.

```bash
pyganizer search "status:open" --per-page 25 -t chromium -t webrtc -t fuchsia
```

```python
from pyganizer import Pyganizer

with Pyganizer(trackers=["chromium", "webrtc", "fuchsia"]) as client:
    result = client.search(query="status:open priority:p1", per_page=25)
    for issue in result.issues:
        print(f"#{issue.id} [{issue.status.name}] {issue.title}")
```

## Documentation

Refer to [the docs](https://pyganizer.mwewa.org) for installation, usage and api reference.
