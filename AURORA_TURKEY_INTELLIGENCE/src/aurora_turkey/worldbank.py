"""World Bank Indicators API connector for Türkiye (country code TUR).

Includes retry handling and a small local cache so temporary API outages do
not make the dashboard unusable.
"""
from pathlib import Path
import json
import time

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

API = "https://api.worldbank.org/v2/country/TUR/indicator/{code}"
CACHE_DIR = Path(__file__).resolve().parents[2] / "data" / "worldbank_cache"
CACHE_TTL_SECONDS = 24 * 60 * 60

INDICATORS = {
    "SP.POP.TOTL": "Population, total",
    "NY.GDP.MKTP.CD": "GDP (current US$)",
    "NY.GDP.PCAP.CD": "GDP per capita (current US$)",
    "FP.CPI.TOTL.ZG": "Inflation, consumer prices (annual %)",
    "SL.UEM.TOTL.ZS": "Unemployment, total (% of labor force)",
    "SP.DYN.LE00.IN": "Life expectancy at birth (years)",
    "SE.XPD.TOTL.GD.ZS": "Government expenditure on education (% of GDP)",
    "AG.LND.AGRI.ZS": "Agricultural land (% of land area)",
    "AG.YLD.CREL.KG": "Cereal yield (kg per hectare)",
    "IT.NET.USER.ZS": "Individuals using the Internet (% of population)",
    "EN.ATM.CO2E.PC": "CO2 emissions (metric tons per capita)",
    "NE.EXP.GNFS.CD": "Exports of goods and services (current US$)",
    "NE.IMP.GNFS.CD": "Imports of goods and services (current US$)",
}


def _session():
    """Create a session that retries temporary connection/server failures."""
    retry = Retry(
        total=3,
        connect=3,
        read=3,
        status=3,
        backoff_factor=1.2,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET"]),
        respect_retry_after_header=True,
    )
    session = requests.Session()
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers.update({"User-Agent": "AURORA-Turkey-Intelligence/1.0"})
    return session


SESSION = _session()


def _cache_path(code, start_year, end_year):
    safe_code = code.replace(".", "_")
    return CACHE_DIR / f"{safe_code}_{start_year}_{end_year}.json"


def _read_cache(path):
    if not path.exists():
        return None
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
        if time.time() - saved.get("saved_at", 0) <= CACHE_TTL_SECONDS:
            return saved.get("rows")
    except (OSError, ValueError, TypeError):
        return None
    return None


def _write_cache(path, rows):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"saved_at": time.time(), "rows": rows}, ensure_ascii=False),
            encoding="utf-8",
        )
    except OSError:
        # Cache is an enhancement; inability to write it must not stop the app.
        pass


def _to_frame(rows, code, source_label="World Bank Open Data"):
    clean_rows = []
    for item in rows or []:
        value = item.get("value")
        if value is None:
            continue
        clean_rows.append({
            "year": int(item["date"]),
            "value": float(value),
            "indicator": INDICATORS[code],
            "indicator_code": code,
            "country": "Türkiye",
            "source": source_label,
        })
    return pd.DataFrame(
        clean_rows,
        columns=["year", "value", "indicator", "indicator_code", "country", "source"],
    ).sort_values("year").reset_index(drop=True)


def fetch_indicator(code, start_year=2000, end_year=2026):
    """Fetch one indicator; use fresh cache first and stale cache on outage."""
    if code not in INDICATORS:
        raise ValueError(f"Indicator not in approved list: {code}")

    cache_file = _cache_path(code, start_year, end_year)
    cached_rows = _read_cache(cache_file)
    if cached_rows is not None:
        return _to_frame(cached_rows, code, "World Bank Open Data (yerel önbellek)")

    params = {
        "format": "json",
        "per_page": 100,
        "date": f"{start_year}:{end_year}",
    }

    try:
        response = SESSION.get(
            API.format(code=code),
            params=params,
            timeout=(10, 90),  # bağlantı 10 sn, sunucu yanıtı en fazla 90 sn
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, list) or len(payload) < 2:
            raise RuntimeError("World Bank API beklenmeyen bir yanıt döndürdü.")
        rows = payload[1] or []
        _write_cache(cache_file, rows)
        return _to_frame(rows, code)
    except (requests.RequestException, ValueError, RuntimeError) as exc:
        # If an older cache exists, show it rather than leaving the dashboard blank.
        if cache_file.exists():
            try:
                saved = json.loads(cache_file.read_text(encoding="utf-8"))
                stale_rows = saved.get("rows", [])
                if stale_rows:
                    return _to_frame(stale_rows, code, "World Bank Open Data (eski önbellek; API erişilemiyor)")
            except (OSError, ValueError, TypeError):
                pass
        raise RuntimeError(
            "World Bank verisine şu anda ulaşılamıyor. İnternet bağlantınızı kontrol edin "
            "ve biraz sonra tekrar deneyin. Ayrıntı: " + str(exc)
        ) from exc


def fetch_many(codes, start_year=2000, end_year=2026):
    """Fetch selected indicators and combine successful results.

    One indicator failing does not discard the other indicators that succeeded.
    """
    frames = []
    errors = []
    for code in codes:
        try:
            frame = fetch_indicator(code, start_year, end_year)
            if not frame.empty:
                frames.append(frame)
        except (RuntimeError, ValueError) as exc:
            errors.append(f"{INDICATORS.get(code, code)}: {exc}")

    if frames:
        result = pd.concat(frames, ignore_index=True)
        result.attrs["warnings"] = errors
        return result
    if errors:
        raise RuntimeError("Seçilen göstergeler alınamadı. " + " | ".join(errors))
    return pd.DataFrame(columns=["year", "value", "indicator", "indicator_code", "country", "source"])
