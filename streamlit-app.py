import streamlit as st
import yfinance as yf

# ────────────── SHARIAH LIST (SAMPLE POPULAR SET) ──────────────
SHARIAH_NAME_TO_CODE = {
    "INARI": "0166.KL",
    "HARTALEGA": "5168.KL",
    "TOPGLOV": "7113.KL",
    "DNEX": "4456.KL",
    "MYEG": "0138.KL",
    "MAYBANK": "1155.KL",
    "CIMB": "1023.KL",
    "PBBANK": "1295.KL",
    "TENAGA": "5347.KL",
    "GAMUDA": "5398.KL",
}

SHARIAH_CODE_TO_NAME = {v.replace('.KL', ''): k for k, v in SHARIAH_NAME_TO_CODE.items()}


st.set_page_config(page_title="ARGUS 2025", page_icon="📈", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top, #0d1117 0%, #05070a 45%, #020304 100%);
        color: #e6edf3;
    }
    .argus-title {
        font-size: 2.25rem;
        font-weight: 800;
        text-align: center;
        color: #58a6ff;
        margin-bottom: 0.25rem;
        letter-spacing: 0.5px;
    }
    .argus-sub {
        text-align: center;
        color: #9fb3c8;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(88,166,255,0.35);
        border-radius: 14px;
        padding: 0.85rem;
    }
    .disclaimer {
        border-left: 4px solid #f2cc60;
        background: rgba(242, 204, 96, 0.12);
        padding: 0.75rem 1rem;
        border-radius: 10px;
        margin-top: 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown("<div class='argus-title'>ARGUS 2025 • Smart Scanner</div>", unsafe_allow_html=True)
st.markdown(
    "<div class='argus-sub'>Bursa focus + cleaner app style • education only, not financial advice</div>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("⚙️ Settings")
    modal = st.number_input("Modal (RM)", value=2000, step=500, min_value=1000)
    confidence_trigger = st.slider("Signal trigger (%)", min_value=70, max_value=95, value=87)
    st.caption("Tip: trigger tinggi = entry lebih ketat")

col1, col2 = st.columns([3, 1])
with col1:
    nama_atau_kod = st.text_input(
        "Masukkan nama/kod saham",
        placeholder="Contoh: INARI, MAYBANK, 0166, 5347",
    )
with col2:
    st.write("\n")
    scan_button = st.button("SCAN", type="primary", use_container_width=True)


def kira_rsi(close_series, period=14):
    delta = close_series.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    rs = gain / loss.replace(0, 1e-9)
    return 100 - (100 / (1 + rs))


def analisis_saham(input_user: str, modal_rm: int):
    input_user = input_user.strip().upper().replace(".KL", "")

    if input_user in SHARIAH_NAME_TO_CODE:
        ticker = SHARIAH_NAME_TO_CODE[input_user]
        nama = input_user
    elif input_user in SHARIAH_CODE_TO_NAME:
        ticker = f"{input_user}.KL"
        nama = SHARIAH_CODE_TO_NAME[input_user]
    else:
        ticker = f"{input_user}.KL"
        nama = input_user

    is_shariah = ticker.replace(".KL", "") in SHARIAH_CODE_TO_NAME

    try:
        df = yf.download(ticker, period="120d", progress=False)
        if len(df) < 40:
            return None, "Data tidak cukup (minimum 40 candle)."

        close = float(df["Close"].iloc[-1])
        rsi = float(kira_rsi(df["Close"]).iloc[-1])
        vol_ratio = float(df["Volume"].iloc[-1] / df["Volume"].tail(20).mean())

        score_raw = 60 + (50 - rsi) + (vol_ratio - 1.0) * 15
        score = int(max(20, min(96, score_raw)))

        budget = modal_rm * 0.8
        unit_shares = int(budget // close)
        lots_100 = unit_shares // 100

        return {
            "nama": nama,
            "ticker": ticker,
            "harga": close,
            "rsi": rsi,
            "vol": vol_ratio,
            "score": score,
            "lots": lots_100,
            "shariah": is_shariah,
            "chart": f"https://www.tradingview.com/chart/?symbol=MYX%3A{ticker.replace('.KL', '')}",
        }, None
    except Exception:
        return None, "Ticker tak jumpa / data feed fail sementara."


if scan_button and nama_atau_kod:
    data, err = analisis_saham(nama_atau_kod, modal)

    if err:
        st.error(f"⚠️ {err}")
    else:
        if data["shariah"]:
            st.success(f"✅ {data['nama']} ({data['ticker']}) — Patuh Shariah (sample list)")
        else:
            st.warning("⚠️ Tidak dijumpai dalam sample list patuh Shariah.")

        a, b, c, d = st.columns(4)
        with a:
            st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
            st.metric("Harga", f"RM {data['harga']:.3f}")
            st.markdown("</div>", unsafe_allow_html=True)
        with b:
            st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
            st.metric("Signal Score", f"{data['score']}%")
            st.markdown("</div>", unsafe_allow_html=True)
        with c:
            st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
            st.metric("Lot (80% modal)", f"{data['lots']} lot")
            st.markdown("</div>", unsafe_allow_html=True)
        with d:
            st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
            st.metric("RSI (14)", f"{data['rsi']:.1f}")
            st.markdown("</div>", unsafe_allow_html=True)

        st.link_button("📊 Buka chart TradingView", data["chart"], use_container_width=True)

        if data["score"] >= confidence_trigger:
            st.success("🔥 Setup melepasi trigger — semak risk sebelum entry.")
            st.balloons()
        elif data["score"] >= confidence_trigger - 7:
            st.info("✅ Hampir kuat — tunggu candle confirmation.")
        else:
            st.info("⏳ Belum cukup kuat — tunggu setup lebih kemas.")

else:
    st.info("Masukkan nama/kod saham dan tekan SCAN.")

st.markdown(
    "<div class='disclaimer'><b>Disclaimer:</b> Tool ini untuk pembelajaran. Bukan nasihat kewangan.</div>",
    unsafe_allow_html=True,
)
