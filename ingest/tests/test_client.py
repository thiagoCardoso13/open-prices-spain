import urllib.error

import pytest

from price_tracker.client import (
    PAGE_SIZE,
    ApiError,
    fetch_with_retries,
    iter_country_records,
)


def rec(i, country="ES"):
    return {"id": i, "location": {"osm_address_country_code": country}}


def pages(total, country="ES"):
    """A fake API serving `total` records, `PAGE_SIZE` per page, and logging the URLs."""
    urls = []

    def fetch(url):
        urls.append(url)
        page = int(url.split("page=")[1].split("&")[0])
        start = (page - 1) * PAGE_SIZE
        ids = range(start + 1, min(start + PAGE_SIZE, total) + 1)
        return {"items": [rec(i, country) for i in ids], "total": total}

    return fetch, urls


def no_sleep(_):
    pass


def test_reads_every_page_and_stops():
    fetch, urls = pages(250)
    got = list(iter_country_records(fetch=fetch, sleep=no_sleep))
    assert [r["id"] for r in got] == list(range(1, 251))
    assert len(urls) == 3


def test_exact_multiple_of_page_size_does_not_ask_for_an_empty_page():
    fetch, urls = pages(200)
    assert len(list(iter_country_records(fetch=fetch, sleep=no_sleep))) == 200
    assert len(urls) == 2


def test_asks_for_the_right_country_filter_and_pauses_between_pages():
    fetch, urls = pages(150)
    waits = []
    list(iter_country_records(fetch=fetch, pause=0.5, sleep=waits.append))
    assert all("location__osm_address_country_code=ES" in u for u in urls)
    assert waits == [0.5]


def test_empty_country_yields_nothing():
    empty = lambda u: {"items": [], "total": 0}  # noqa: E731
    assert list(iter_country_records(fetch=empty, sleep=no_sleep)) == []


def test_ignored_filter_is_detected():
    fetch, _ = pages(100, country="FR")
    with pytest.raises(ApiError, match="not 'ES'"):
        list(iter_country_records(fetch=fetch, sleep=no_sleep))


def test_malformed_body_is_an_error():
    with pytest.raises(ApiError, match="items"):
        list(iter_country_records(fetch=lambda u: {"oops": 1}, sleep=no_sleep))


def test_stops_after_max_pages():
    fetch = lambda u: {"items": [rec(1)], "total": 10**9}  # noqa: E731
    with pytest.raises(ApiError, match="forever"):
        list(iter_country_records(fetch=fetch, sleep=no_sleep, max_pages=3))


def http_error(code):
    return urllib.error.HTTPError("u", code, "x", {}, None)


def test_retries_transient_errors_with_doubling_waits():
    calls = []
    waits = []

    def flaky(url):
        calls.append(url)
        if len(calls) < 4:
            raise http_error(503)
        return {"ok": True}

    assert fetch_with_retries("u", flaky, attempts=4, sleep=waits.append) == {"ok": True}
    assert waits == [5, 10, 20]


def test_gives_up_after_the_attempts():
    def down(url):
        raise http_error(503)

    with pytest.raises(ApiError, match="3 attempt"):
        fetch_with_retries("u", down, attempts=3, sleep=no_sleep)


def test_does_not_retry_client_errors():
    calls = []

    def bad(url):
        calls.append(1)
        raise http_error(404)

    with pytest.raises(ApiError):
        fetch_with_retries("u", bad, sleep=no_sleep)
    assert len(calls) == 1


def test_retries_network_errors_and_rate_limits():
    errors = iter([urllib.error.URLError("dns"), http_error(429), None])

    def fetch(url):
        e = next(errors)
        if e:
            raise e
        return {"ok": 1}

    assert fetch_with_retries("u", fetch, sleep=no_sleep) == {"ok": 1}
