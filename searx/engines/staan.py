# SPDX-License-Identifier: AGPL-3.0-or-later
"""Engine to search using the Staan Web Search API.

.. _Staan Web Search API: https://docs.staan.ai/docs/web-search

Configuration
=============

The engine has the following mandatory setting:

- :py:obj:`api_key`

.. code:: yaml

  - name: staan
    engine: staan
    api_key: 'YOUR-API-KEY'  # required

The API supports paging.
"""

import typing as t

from urllib.parse import urlencode

from searx.exceptions import SearxEngineAPIException
from searx.result_types import EngineResults, MainResult

if t.TYPE_CHECKING:
    from searx.extended_types import SXNG_Response
    from searx.search.processors import OnlineParams

about = {
    "website": "https://staan.ai",
    "wikidata_id": "Q135670412",
    "official_api_documentation": "https://docs.staan.ai/docs/web-search",
    "use_official_api": True,
    "require_api_key": True,
    "results": "JSON",
}

api_key: str = ""
"""API key for Staan Web Search API (required)."""

categories = ["general", "web"]
paging = True
safesearch = True
safesearch_map = {2: "strict", 1: "strict", 0: "off"}
language_support = True
time_range_support = False

results_per_page: int = 10
"""Maximum number of results per page."""

base_url = "https://api.staan.ai/v2/search/web"

max_page = 4

staan_markets: list[str] = ["en-us", "fr-fr", "de-de"]


def parse_search_result(result: dict[str, t.Any]) -> MainResult:
    return MainResult(
        template="default.html",
        title=result.get("title", ""),
        content=result.get("snippet", ""),
        url=result.get("url", ""),
    )


def setup(_: dict[str, t.Any()]) -> bool | None:
    """Initialize the engine."""
    if not api_key:
        raise SearxEngineAPIException("No API key provided")


def request(query: str, params: "OnlineParams") -> None:
    """Create the API request."""
    search_args: dict[str, str | int | None] = {
        "q": query,
        "count": results_per_page,
        "offset": (params["pageno"] - 1) * 10,
        "text_decorations": False,
        "market": traits.get_region(params["searxng_locale"], staan_markets[0]),
    }

    # Apply SafeSearch
    search_args["safesearch"] = safesearch_map.get(params["safesearch"], "off")

    params["url"] = f"{base_url}?{urlencode(search_args)}"
    params["headers"]["Authorization"] = f"Bearer {api_key}"
    params["headers"]["Accept"] = "application/json"
    params["headers"]["Cache-Control"] = "no-cache"


def response(resp: "SXNG_Response") -> EngineResults:
    """Process the API response and return results."""
    data = resp.json()

    res = EngineResults()
    results_json = (data.get("web") or {}).get("results", [])
    for result in results_json:
        res.add(parse_search_result(result))

    return res
