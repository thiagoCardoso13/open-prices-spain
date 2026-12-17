from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator
from typing import Any

from . import USER_AGENT

BASE_URL = "https://prices.openfoodfacts.org/api/v1/prices"
PAGE_SIZE = 100
# `location__osm_address_country_code` is the right filter. A wrong name is ignored by the API
# without any error and returns worldwide data, so the code also checks every record it gets.
COUNTRY_FILTER = "location__osm_address_country_code"

Fetch = Callable[[str], dict[str, Any]]


class ApiError(RuntimeError):
    """The API failed in a way retries did not fix, or sent data we cannot trust."""


def http_fetch(url: str, timeout: float = 60.0) -> dict[str, Any]:
    request = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
        return json.load(response)


def _retryable(error: Exception) -> bool:
    if isinstance(error, urllib.error.HTTPError):
        return error.code == 429 or error.code >= 500
    return isinstance(error, (urllib.error.URLError, TimeoutError, ConnectionError))


def fetch_with_retries(
    url: str,
    fetch: Fetch = http_fetch,
    attempts: int = 6,
    sleep: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    """Fetch one URL, retrying transient failures with doubling waits (5 s up to 80 s)."""
    for attempt in range(1, attempts + 1):
        try:
            return fetch(url)
        except Exception as error:  # noqa: BLE001 - re-raised unless retryable
            if not _retryable(error) or attempt == attempts:
                raise ApiError(f"request failed after {attempt} attempt(s): {error}") from error
            sleep(5 * 2 ** (attempt - 1))
    raise AssertionError("unreachable")


def iter_country_records(
    country: str = "ES",
    fetch: Fetch = http_fetch,
    pause: float = 0.5,
    sleep: Callable[[float], None] = time.sleep,
    max_pages: int = 200,
) -> Iterator[dict[str, Any]]:
    """Every price record of one country, page by page, with a pause between pages.

    Raises ApiError if a record belongs to another country: that means the filter was ignored.
    """
    page = 1
    while page <= max_pages:
        url = f"{BASE_URL}?size={PAGE_SIZE}&page={page}&{COUNTRY_FILTER}={country}&order_by=id"
        body = fetch_with_retries(url, fetch, sleep=sleep)
        items = body.get("items")
        if not isinstance(items, list):
            raise ApiError("response has no 'items' list")
        for record in items:
            found = (record.get("location") or {}).get("osm_address_country_code")
            if found != country:
                raise ApiError(f"record {record.get('id')} is from {found!r}, not {country!r}")
            yield record
        total = body.get("total")
        if not items or not isinstance(total, int) or page * PAGE_SIZE >= total:
            return
        page += 1
        sleep(pause)
    raise ApiError(f"stopped after {max_pages} pages: refusing to loop forever")
