
import pandas as pd
import numpy as np
import yfinance as yf


STOCKS = {
    "Reliance Industries": "RELIANCE.NS",
    "TCS": "TCS.NS",
    "Infosys": "INFY.NS",
    "HDFC Bank": "HDFCBANK.NS",
    "ITC": "ITC.NS"
}


def download_stock_data(ticker, period):
    data = yf.download(
        ticker,
        period=period,
        auto_adjust=True,
        progress=False
    )

    if data.empty:
        raise ValueError("No stock data available.")

    # Handle Yahoo Finance MultiIndex columns
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values("Price")

    data = data.loc[:, ~data.columns.duplicated()].copy()

    required_columns = ["Open", "High", "Low", "Close", "Volume"]

    for column in required_columns:
        if column not in data.columns:
            raise ValueError(f"Missing column: {column}")

    data = data.dropna(subset=["Close"])

    return data


def calculate_indicators(data):
    data = data.copy()

    # Daily percentage returns
    data["Daily_Return"] = data["Close"].pct_change() * 100

    # 20-day rolling volatility
    data["Rolling_Volatility"] = (
        data["Daily_Return"].rolling(window=20).std()
    )

    # 20-day average trading volume
    data["Average_Volume_20D"] = (
        data["Volume"].rolling(window=20).mean()
    )

    # Volume ratio
    data["Volume_Ratio"] = (
        data["Volume"] / data["Average_Volume_20D"]
    )

    return data


def calculate_stock_metrics(data):
    returns = data["Daily_Return"].dropna()

    latest_price = float(data["Close"].iloc[-1])

    previous_price = (
        float(data["Close"].iloc[-2])
        if len(data) >= 2 else latest_price
    )

    price_change = latest_price - previous_price

    percentage_change = (
        (price_change / previous_price) * 100
        if previous_price != 0 else 0
    )

    metrics = {
        "Latest Price": latest_price,
        "Price Change": price_change,
        "Percentage Change": percentage_change,
        "Period High": float(data["High"].max()),
        "Period Low": float(data["Low"].min()),
        "Average Volume": float(data["Volume"].mean()),
        "Average Daily Return": float(returns.mean()) if not returns.empty else 0,
        "Daily Volatility": float(returns.std()) if len(returns) > 1 else 0,
        "Annualized Volatility": (
            float(returns.std() * np.sqrt(252))
            if len(returns) > 1 else 0
        )
    }

    return metrics


def detect_unusual_movements(data):
    data = data.copy()

    returns = data["Daily_Return"]

    mean_return = returns.mean()
    std_return = returns.std()

    if pd.isna(std_return) or std_return == 0:
        return data.iloc[0:0].copy()

    upper_limit = mean_return + (2 * std_return)
    lower_limit = mean_return - (2 * std_return)

    unusual = data[
        (returns > upper_limit) |
        (returns < lower_limit)
    ].copy()

    return unusual


def compare_stocks(period):
    closing_prices = {}

    for name, ticker in STOCKS.items():
        try:
            data = download_stock_data(ticker, period)
            closing_prices[name] = data["Close"]
        except Exception:
            continue

    if not closing_prices:
        raise ValueError("Unable to download comparison data.")

    prices = pd.DataFrame(closing_prices)

    daily_returns = prices.pct_change() * 100

    comparison = pd.DataFrame({
        "Average Daily Return (%)": daily_returns.mean(),
        "Daily Volatility (%)": daily_returns.std(),
        "Best Daily Return (%)": daily_returns.max(),
        "Worst Daily Return (%)": daily_returns.min(),
        "Total Return (%)": (
            (prices.iloc[-1] / prices.iloc[0]) - 1
        ) * 100
    })

    comparison["Annualized Volatility (%)"] = (
        comparison["Daily Volatility (%)"] * np.sqrt(252)
    )

    return prices, daily_returns, comparison
