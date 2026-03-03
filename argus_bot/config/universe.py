"""Tradable universe definitions for ARGUS.

Includes Bursa Malaysia, US equities, crypto, and commodities proxies.
"""

from dataclasses import dataclass
from typing import Literal

AssetClass = Literal["crypto", "us_stock", "bursa_stock", "commodity"]


@dataclass(frozen=True)
class Instrument:
    symbol: str
    source: Literal["yfinance", "ccxt"]
    asset_class: AssetClass
    notes: str = ""


DEFAULT_UNIVERSE: list[Instrument] = [
    # Crypto (CCXT spot pairs)
    Instrument("BTC/USDT", "ccxt", "crypto", "Primary crypto benchmark"),
    Instrument("ETH/USDT", "ccxt", "crypto", "Secondary crypto benchmark"),

    # US equities / ETFs (Yahoo symbols)
    Instrument("SPY", "yfinance", "us_stock", "US market beta"),
    Instrument("QQQ", "yfinance", "us_stock", "US growth beta"),
    Instrument("AAPL", "yfinance", "us_stock", "Liquid mega-cap"),
    Instrument("MSFT", "yfinance", "us_stock", "Liquid mega-cap"),

    # Bursa Malaysia liquid names (Yahoo .KL suffix)
    Instrument("5168.KL", "yfinance", "bursa_stock", "Hartalega"),
    Instrument("1295.KL", "yfinance", "bursa_stock", "Public Bank"),
    Instrument("5347.KL", "yfinance", "bursa_stock", "Tenaga Nasional"),

    # Commodities via liquid Yahoo proxies/futures CFDs
    Instrument("GC=F", "yfinance", "commodity", "Gold futures"),
    Instrument("CL=F", "yfinance", "commodity", "WTI Crude Oil futures"),
]
