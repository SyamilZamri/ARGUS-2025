"""Run first data collection pass for ARGUS multi-asset universe."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from argus_bot.config.universe import DEFAULT_UNIVERSE
from argus_bot.data.collector import collect_universe, save_feature_store


def main() -> None:
    Path("data/bronze").mkdir(parents=True, exist_ok=True)

    df = collect_universe(
        DEFAULT_UNIVERSE,
        yf_interval="1d",
        yf_lookback="1y",
        ccxt_timeframe="1h",
        ccxt_limit=500,
        ccxt_exchange="binance",
    )
    save_feature_store(df, "data/bronze/market_ohlcv.parquet")
    print("Saved rows:", len(df))
    print(df.groupby("asset_class")["symbol"].nunique())


if __name__ == "__main__":
    main()
