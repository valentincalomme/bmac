import json
from pathlib import Path

from data import store

from bmac import JsonFormat, Severity, check, write_file

links = [
    {
        "title": link.title,
        "url": str(link.url),
        "folder": link.category,
        "tags": link.tags,
    }
    for link in store.load()["links"]
]
bookmarks = JsonFormat().read(json.dumps({"title": "Our links", "bookmarks": links}))

issues = check(bookmarks)
if any(issue.severity is Severity.ERROR for issue in issues):
    raise SystemExit("\n".join(map(str, issues)))
write_file(bookmarks, Path("bookmarks.html"))
