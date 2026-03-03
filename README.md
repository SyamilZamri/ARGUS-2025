# ARGUS-2025

Institutional-style autonomous trading assistant blueprint focused on **crypto + Bursa + US stocks + commodities**.

## 1) Top strategy variants (2026 realistic)

### Variant A — Hybrid Predictive Alpha + RL Execution (**recommended**)
- Supervised ensemble predicts direction/return (`LSTM/Transformer + LightGBM/XGBoost`).
- RL (PPO/SAC) controls execution timing and position sizing under risk constraints.
- Best balance of performance, debuggability, and survivability for beginner-intermediate traders.

**Pros**
- Better sample efficiency than pure RL.
- Easier post-trade diagnostics (SHAP on tabular model).
- Modular retraining across asset classes.

**Cons**
- More engineering components to maintain.

### Variant B — Regime momentum + sentiment/on-chain gate
- Trend-following core with volatility regime switching.
- Sentiment/on-chain acts as filter, not standalone signal.

**Pros:** simpler and robust during strong trends.  
**Cons:** laggy in reversals, noisy sentiment during news shocks.

### Variant C — Mean-reversion + breakout dual-mode
- Mean-revert in ranges, breakout in compression expansions.

**Pros:** captures two classic structures.  
**Cons:** regime misclassification risk is high.

## 2) Recommended path for Malaysia beginner-intermediate

Pick **Variant A** with a staged rollout:
1. Build stable data + backtest + risk engine first.
2. Start with LightGBM baseline before deep learning.
3. Add LSTM/Transformer only when baseline is cost-robust.
4. Add PPO execution layer in paper trading.
5. Live deploy only after walk-forward and Monte Carlo robustness checks.

## 3) Practical architecture (including commodities)

### Asset coverage
- **Crypto:** BTC/USDT, ETH/USDT (CCXT)
- **US stocks/ETFs:** SPY, QQQ, AAPL, MSFT (Yahoo)
- **Bursa:** liquid `.KL` symbols (Yahoo)
- **Commodities:** Gold `GC=F`, WTI Oil `CL=F` (Yahoo proxies/futures)

### Pipeline
1. **Collector** → unified OHLCV schema across sources.
2. **Feature store** → save parquet partitions (bronze/silver/gold).
3. **Model layer** → predictive ensemble + calibration.
4. **Policy layer** → RL execution with transaction-cost-aware reward.
5. **Risk layer** → 1%-2% risk cap, ATR stops, drawdown breaker.
6. **Monitoring** → Telegram/Discord alerts + dashboard.

## 4) Starter project structure

```text
ARGUS-2025/
├── argus_bot/
│   ├── config/
│   │   └── universe.py          # Multi-asset universe, incl. commodities
│   └── data/
│       └── collector.py         # yfinance + ccxt collector (unified schema)
├── scripts/
│   └── bootstrap_data_pipeline.py
├── data/
│   └── bronze/                  # generated parquet output
├── requirements.txt
└── README.md
```

## 5) Quick start

```bash
pip install -r requirements.txt
python scripts/bootstrap_data_pipeline.py
```

Output: `data/bronze/market_ohlcv.parquet` containing normalized candles for crypto, US, Bursa, and commodities.

## 6) What to build next

1. Add feature builder (RSI/MACD/ATR/VWAP + sentiment/on-chain joins).
2. Add walk-forward training harness.
3. Add realistic slippage/fees in custom Gym env.
4. Add risk constraints in env and live executor.
5. Add SHAP report and decision logs.
