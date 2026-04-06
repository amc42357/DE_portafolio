from __future__ import annotations

import logging
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)


def build_session() -> requests.Session:
    retry = Retry(
        total=4,
        connect=3,
        read=3,
        backoff_factor=0.6,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
    )
    adapter = HTTPAdapter(max_retries=retry)
    session = requests.Session()
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers.update({"User-Agent": "portfolio-lakehouse/1.0 (data-engineering-portfolio)"})
    return session


def get_json(url: str, params: dict[str, Any] | None = None, timeout: int = 60) -> Any:
    session = build_session()
    logger.info("GET %s", url)
    resp = session.get(url, params=params, timeout=timeout)
    resp.raise_for_status()
    return resp.json()
