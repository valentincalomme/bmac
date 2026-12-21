"""Model-to-model transformations. Models are immutable, so each returns a new one."""

from __future__ import annotations

from bmac.model import BookmarkFile, Folder


def wrap_in_folder(model: BookmarkFile, title: str) -> BookmarkFile:
    """Put every top-level item into one folder, so a browser import lands in one place."""
    folder = Folder(title=title, items=model.items)
    return model.model_copy(update={"items": (folder,)})
