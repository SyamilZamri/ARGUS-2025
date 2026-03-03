"""Multi-asset OHLCV collector for ARGUS.

This module is intentionally lightweight and production-oriented:
- yfinance for stocks/Bursa/commodity proxies.
- ccxt for crypto exchange OHLCV.
- unified output schema for downstream feature store.
"""

from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
from typing import Iterable

import pandas as pd
import yfinance as yf

from argus_bot.config.universe import Instrument


def _normalize_ohlcv(df: pd.DataFrame, symbol: str, asset_class: str, source: str) -> pd.DataFrame:
    out = df.copy()
    out = out.rename(
        columns={
            "Open": "open",
            "High": "high",
            "Low": "low",
            "Close": "close",
            "Volume": "volume",
        }
    )
    keep = ["open", "high", "low", "close", "volume"]
    out = out[keep]
    out.index.name = "timestamp"
    out = out.reset_index()
    out["timestamp"] = pd.to_datetime(out["timestamp"], utc=True)
    out["symbol"] = symbol
    out["asset_class"] = asset_class
    out["source"] = source
    return out[["timestamp", "symbol", "asset_class", "source", *keep]]


def fetch_yfinance(symbol: str, interval: str = "1d", lookback: str = "2y") -> pd.DataFrame:
    df = yf.download(symbol, interval=interval, period=lookback, auto_adjust=False, progress=False)
    if df.empty:
        raise ValueError(f"No Yahoo data returned for {symbol}")
    return df


def fetch_ccxt(symbol: str, timeframe: str = "1h", limit: int = 1000, exchange_id: str = "binance") -> pd.DataFrame:
    # Lazy import keeps non-crypto installs usable.
    import ccxt  # type: ignore

    exchange_cls = getattr(ccxt, exchange_id)
    exchange = exchange_cls({"enableRateLimit": True})
    candles = exchange.fetch_ohlcv(symbol=symbol, timeframe=timeframe, limit=limit)
    if not candles:
        raise ValueError(f"No CCXT data returned for {symbol} on {exchange_id}")

    out = pd.DataFrame(candles, columns=["timestamp", "open", "high", "low", "close", "volume"])
    out["timestamp"] = pd.to_datetime(out["timestamp"], unit="ms", utc=True)
    return out


def collect_universe(
    instruments: Iterable[Instrument],
    yf_interval: str = "1d",
    yf_lookback: str = "2y",
    ccxt_timeframe: str = "1h",
    ccxt_limit: int = 1000,
    ccxt_exchange: str = "binance",
    skip_errors: bool = True,
) -> pd.DataFrame:
    batches: list[pd.DataFrame] = []

    for inst in instruments:
        meta = asdict(inst)
        try:
            if inst.source == "yfinance":
                raw = fetch_yfinance(inst.symbol, interval=yf_interval, lookback=yf_lookback)
                batches.append(_normalize_ohlcv(raw, inst.symbol, inst.asset_class, inst.source))
            elif inst.source == "ccxt":
                raw = fetch_ccxt(inst.symbol, timeframe=ccxt_timeframe, limit=ccxt_limit, exchange_id=ccxt_exchange)
                raw["symbol"] = inst.symbol
                raw["asset_class"] = inst.asset_class
                raw["source"] = inst.source
                batches.append(raw[["timestamp", "symbol", "asset_class", "source", "open", "high", "low", "close", "volume"]])
            else:
                raise ValueError(f"Unsupported source: {meta}")
        except Exception as exc:  # noqa: BLE001
            if not skip_errors:
                raise
            print(f"[WARN] Skipping {inst.symbol} ({inst.source}): {exc}")

    if not batches:
        return pd.DataFrame(columns=["timestamp", "symbol", "asset_class", "source", "open", "high", "low", "close", "volume"])

    full = pd.concat(batches, ignore_index=True)
    full = full.sort_values(["symbol", "timestamp"]).reset_index(drop=True)
    full["collected_at_utc"] = datetime.now(timezone.utc)
    return full


def save_feature_store(df: pd.DataFrame, path: str = "data/bronze/market_ohlcv.parquet") -> None:
    df.to_parquet(path, index=False)


if __name__ == "__main__":
    from argus_bot.config.universe import DEFAULT_UNIVERSE

    frame = collect_universe(DEFAULT_UNIVERSE)
    print(frame.groupby(["asset_class", "symbol"]).size().head(20))
