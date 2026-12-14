
import matplotlib.pyplot as plt
import pandas as pd


def closing_price_chart(data, stock_name):
    fig, ax = plt.subplots(figsize=(12, 5))

    ax.plot(data.index, data["Close"], label="Closing Price")

    ax.set_title(f"{stock_name} - Closing Price History")
    ax.set_xlabel("Date")
    ax.set_ylabel("Price (₹)")

    ax.legend()
    ax.grid(True, alpha=0.3)

    fig.tight_layout()
    return fig


def daily_returns_chart(data, stock_name):
    fig, ax = plt.subplots(figsize=(12, 5))

    returns = data["Daily_Return"].dropna()

    ax.plot(returns.index, returns, linewidth=0.8)

    ax.axhline(0, linestyle="--", alpha=0.7)

    ax.set_title(f"{stock_name} - Daily Returns")
    ax.set_xlabel("Date")
    ax.set_ylabel("Daily Return (%)")

    ax.grid(True, alpha=0.3)

    fig.tight_layout()
    return fig


def volatility_chart(data, stock_name):
    fig, ax = plt.subplots(figsize=(12, 5))

    ax.plot(
        data.index,
        data["Rolling_Volatility"],
        label="20-Day Rolling Volatility"
    )

    ax.set_title(f"{stock_name} - Rolling Volatility")
    ax.set_xlabel("Date")
    ax.set_ylabel("Volatility (%)")

    ax.legend()
    ax.grid(True, alpha=0.3)

    fig.tight_layout()
    return fig


def volume_chart(data, stock_name):
    fig, ax = plt.subplots(figsize=(12, 5))

    ax.bar(
        data.index,
        data["Volume"],
        label="Trading Volume"
    )

    ax.set_title(f"{stock_name} - Trading Volume")
    ax.set_xlabel("Date")
    ax.set_ylabel("Volume")

    ax.grid(True, alpha=0.3)

    fig.tight_layout()
    return fig


def correlation_heatmap(daily_returns):
    correlation = daily_returns.corr()

    fig, ax = plt.subplots(figsize=(9, 6))

    image = ax.imshow(
        correlation,
        cmap="coolwarm",
        vmin=-1,
        vmax=1
    )

    ax.set_xticks(range(len(correlation.columns)))
    ax.set_yticks(range(len(correlation.columns)))

    ax.set_xticklabels(correlation.columns, rotation=45, ha="right")
    ax.set_yticklabels(correlation.columns)

    for i in range(len(correlation)):
        for j in range(len(correlation)):
            value = correlation.iloc[i, j]

            if pd.notna(value):
                ax.text(
                    j, i,
                    f"{value:.2f}",
                    ha="center",
                    va="center"
                )

    ax.set_title("Stock Return Correlation Heatmap")

    fig.colorbar(image, ax=ax, label="Correlation")

    fig.tight_layout()
    return fig


def comparison_chart(comparison):
    fig, ax = plt.subplots(figsize=(11, 5))

    comparison["Total Return (%)"].plot(
        kind="bar",
        ax=ax
    )

    ax.set_title("Stock Performance Comparison")
    ax.set_xlabel("Stock")
    ax.set_ylabel("Total Return (%)")

    ax.axhline(0, linestyle="--", alpha=0.7)
    ax.grid(axis="y", alpha=0.3)

    fig.tight_layout()
    return fig
