import yfinance as yf


def get_signal(symbol="EURUSD=X"):
    try:
        df = yf.download(symbol, period="1d", interval="1m", progress=False)
    except Exception as e:
        return f"PA PRAN DESIZYON | Erè done mache ({symbol}): {e}"

    if df is None or df.empty or len(df) < 25:
        return f"PA PRAN DESIZYON | Pa gen ase done 1m pou {symbol}"

    close = df["Close"].squeeze()
    ema9 = close.ewm(span=9, adjust=False).mean()
    ema21 = close.ewm(span=21, adjust=False).mean()

    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, 1e-9)
    rsi = 100 - (100 / (1 + rs))

    last_ema9 = float(ema9.iloc[-1])
    last_ema21 = float(ema21.iloc[-1])
    last_rsi = float(rsi.iloc[-1])
    volatility = float(close.pct_change().tail(10).std() * 100)

    if volatility > 0.25:
        return (
            f"PA PRAN DESIZYON | {symbol} | Volatilite twòp ({volatility:.2f}%) | "
            f"RSI: {last_rsi:.1f}"
        )

    if last_ema9 > last_ema21 and last_rsi < 70:
        confiance = min(90, max(55, int(60 + (70 - last_rsi) * 0.5)))
        return (
            f"ACHTE ({confiance}%) | {symbol} | EMA9 > EMA21 | "
            f"RSI: {last_rsi:.1f}"
        )

    if last_ema9 < last_ema21 and last_rsi > 30:
        confiance = min(90, max(55, int(60 + (last_rsi - 30) * 0.5)))
        return (
            f"VANN ({confiance}%) | {symbol} | EMA9 < EMA21 | "
            f"RSI: {last_rsi:.1f}"
        )

    return (
        f"PA PRAN DESIZYON | {symbol} | Pa gen siyal klè | "
        f"RSI: {last_rsi:.1f}"
    )


if __name__ == "__main__":
    print(get_signal("EURUSD=X"))
