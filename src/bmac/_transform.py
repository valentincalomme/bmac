"""Model-to-model transformations. Models are immutable, so each returns a new one."""

from __future__ import annotations

from bmac.model import BookmarkFile, Folder


def wrap_in_folder(model: BookmarkFile, title: str) -> BookmarkFile:
    """Put every top-level item into one folder, so a browser import lands in one place.

    Only a top-level folder can be the toolbar, so a folder that was it no longer is.
    """
    items = tuple(
        item.model_copy(update={"toolbar": False}) if isinstance(item, Folder) else item
        for item in model.items
    )
    folder = Folder(title=title, items=items)
    return model.model_copy(update={"items": (folder,)})
