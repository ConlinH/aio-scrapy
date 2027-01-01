from dataclasses import dataclass
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from aioscrapy.core.scraper import Scraper


@dataclass(frozen=True)
class Author:
    name: str


@dataclass
class Book:
    title: str
    author: Author


@pytest.fixture
def scraper():
    return SimpleNamespace(
        slot=SimpleNamespace(itemproc_size=0),
        spider=SimpleNamespace(),
        itemproc=SimpleNamespace(process_item=AsyncMock(return_value={'saved': True})),
        _itemproc_finished=AsyncMock(),
    )


@pytest.mark.asyncio
async def test_dataclass_becomes_a_pipeline_dict(scraper):
    book = Book('Title', Author('Ada'))
    await Scraper._process_spidermw_output(scraper, book, None, None)

    expected = {'title': 'Title', 'author': {'name': 'Ada'}}
    scraper.itemproc.process_item.assert_awaited_once_with(expected, scraper.spider)
    scraper._itemproc_finished.assert_awaited_once_with(expected, {'saved': True}, None)
    assert isinstance(book.author, Author)


@pytest.mark.asyncio
async def test_plain_dict_keeps_its_identity(scraper):
    item = {'title': 'Book'}
    await Scraper._process_spidermw_output(scraper, item, None, None)
    assert scraper.itemproc.process_item.await_args.args[0] is item


@pytest.mark.asyncio
async def test_dataclass_type_is_not_an_item(scraper):
    await Scraper._process_spidermw_output(scraper, Book, None, None)
    scraper.itemproc.process_item.assert_not_awaited()
    assert scraper.slot.itemproc_size == 0
