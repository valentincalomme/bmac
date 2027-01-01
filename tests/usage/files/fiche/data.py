from typing import Annotated

from fiche import Record, Store, Unique
from pydantic import HttpUrl

store = Store()


@store.collection("links.yaml")
class Link(Record):
    title: str
    url: Annotated[HttpUrl, Unique()]
    category: str
    tags: list[str] = []
