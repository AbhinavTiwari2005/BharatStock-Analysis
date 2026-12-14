
import streamlit as st
import pandas as pd

from analysis import (
    STOCKS,
    download_stock_data,
    calculate_indicators,
    calculate_stock_metrics,
    detect_unusual_movements,
    compare_stocks
)

from visualization import (
    closing_price_chart,
    daily_returns_chart,
    volatility_chart,
    volume_chart,
    correlation_heatmap,
    comparison_chart
)


# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="BharatStock Analytics",
    page_icon="📊",
    layout="wide"
)


# ----------------------------------
# CUSTOM CSS
# ----------------------------------

st.markdown("""
<style>
    .main {
        background-color: #f7f9fc;
    }

    .block-container {
        padding-top: 2rem;
    }

    h1 {
        color: #163a63;
    }

    h2, h3 {
        color: #24527a;
    }
</style>
""", unsafe_allow_html=True)


# ----------------------------------
# SIDEBAR
# ----------------------------------

st.sidebar.title("BharatStock Analytics")

st.sidebar.markdown("---")

selected_stock = st.sidebar.selectbox(
    "Select Stock",
    list(STOCKS.keys())
)

ticker = STOCKS[selected_stock]

period_options = {
    "1 Month": "1mo",
    "3 Months": "3mo",
    "6 Months": "6mo",
    "1 Year": "1y",
    "2 Years": "2y",
    "5 Years": "5y"
}

selected_period = st.sidebar.selectbox(
    "Select Time Period",
    list(period_options.keys()),
    index=3
)

period = period_options[selected_period]

st.sidebar.markdown("---")

st.sidebar.caption(
    "Data source: Yahoo Finance"
)



# ----------------------------------
# MAIN HEADING
# ----------------------------------

st.title("BharatStock Analytics")

st.markdown(
    "### Indian Stock Market Analysis Dashboard"
)

st.write(
    "Explore historical stock data, performance, "
    "volatility, trading volume and market correlations."
)

st.markdown("---")


# ----------------------------------
# DOWNLOAD DATA
# ----------------------------------

@st.cache_data(ttl=300)
def get_stock_data(ticker, period):
    data = download_stock_data(ticker, period)
    return calculate_indicators(data)


try:
    with st.spinner("Fetching stock market data..."):
        stock = get_stock_data(ticker, period)

except Exception as error:
    st.error(f"Unable to load stock data: {error}")
    st.info(
        "Check your internet connection and try again later."
    )
    st.stop()


if len(stock) < 2:
    st.warning("Not enough data available for analysis.")
    st.stop()


metrics = calculate_stock_metrics(stock)


# ----------------------------------
# STOCK OVERVIEW
# ----------------------------------

st.subheader(f"{selected_stock} Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Latest Price",
    f"₹{metrics['Latest Price']:,.2f}",
    f"{metrics['Percentage Change']:.2f}%"
)

col2.metric(
    "Period High",
    f"₹{metrics['Period High']:,.2f}"
)

col3.metric(
    "Period Low",
    f"₹{metrics['Period Low']:,.2f}"
)

col4.metric(
    "Average Volume",
    f"{metrics['Average Volume']:,.0f}"
)

col5, col6, col7 = st.columns(3)

col5.metric(
    "Average Daily Return",
    f"{metrics['Average Daily Return']:.3f}%"
)

col6.metric(
    "Daily Volatility",
    f"{metrics['Daily Volatility']:.3f}%"
)

col7.metric(
    "Annualized Volatility",
    f"{metrics['Annualized Volatility']:.2f}%"
)


st.markdown("---")


# ----------------------------------
# TABS
# ----------------------------------

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Overview",
    "Daily Returns",
    "Volatility",
    "Volume Analysis",
    "Stock Comparison",
    "Unusual Movements"
])


# ----------------------------------
# TAB 1: OVERVIEW
# ----------------------------------

with tab1:

    st.subheader("Closing Price History")

    fig = closing_price_chart(stock, selected_stock)

    st.pyplot(fig)
    import matplotlib.pyplot as plt
    plt.close(fig)

    st.subheader("Historical Data")

    st.dataframe(
        stock.tail(20),
        use_container_width=True
    )


# ----------------------------------
# TAB 2: DAILY RETURNS
# ----------------------------------

with tab2:

    st.subheader("Daily Returns Analysis")

    fig = daily_returns_chart(stock, selected_stock)

    st.pyplot(fig)

    import matplotlib.pyplot as plt
    plt.close(fig)

    st.write(
        "Daily return represents the percentage change "
        "in closing price compared with the previous trading day."
    )

    st.dataframe(
        stock[["Close", "Daily_Return"]].tail(20),
        use_container_width=True
    )


# ----------------------------------
# TAB 3: VOLATILITY
# ----------------------------------

with tab3:

    st.subheader("20-Day Rolling Volatility")

    fig = volatility_chart(stock, selected_stock)

    st.pyplot(fig)

    import matplotlib.pyplot as plt
    plt.close(fig)

    st.write(
        "Volatility measures the variation in daily returns. "
        "Higher volatility indicates larger price fluctuations."
    )


# ----------------------------------
# TAB 4: VOLUME ANALYSIS
# ----------------------------------

with tab4:

    st.subheader("Trading Volume Analysis")

    fig = volume_chart(stock, selected_stock)

    st.pyplot(fig)

    import matplotlib.pyplot as plt
    plt.close(fig)

    st.subheader("Volume Spike Detection")

    volume_spikes = stock[
        stock["Volume_Ratio"] > 2
    ].copy()

    if volume_spikes.empty:
        st.info("No significant volume spikes detected.")
    else:
        st.write(
            "Days when trading volume was more than "
            "twice its 20-day average:"
        )

        st.dataframe(
            volume_spikes[
                ["Close", "Volume", "Average_Volume_20D", "Volume_Ratio"]
            ],
            use_container_width=True
        )


# ----------------------------------
# TAB 5: STOCK COMPARISON
# ----------------------------------

with tab5:

    st.subheader("Compare Five Indian Stocks")

    if st.button("Run Stock Comparison"):

        try:
            with st.spinner("Comparing stocks..."):

                prices, daily_returns, comparison = (
                    compare_stocks(period)
                )

            st.success("Comparison completed!")

            st.write("### Performance Comparison")

            st.dataframe(
                comparison.round(3),
                use_container_width=True
            )

            st.write("### Total Return Comparison")

            fig = comparison_chart(comparison)

            st.pyplot(fig)

            import matplotlib.pyplot as plt
            plt.close(fig)

            st.write("### Correlation Heatmap")

            fig = correlation_heatmap(daily_returns)

            st.pyplot(fig)

            plt.close(fig)

            st.write("### Closing Prices")

            st.line_chart(prices)

        except Exception as error:
            st.error(f"Comparison failed: {error}")


# ----------------------------------
# TAB 6: UNUSUAL MOVEMENTS
# ----------------------------------

with tab6:

    st.subheader("Unusual Market Movement Detection")

    unusual = detect_unusual_movements(stock)

    st.write(
        "This analysis identifies daily returns that are "
        "more than two standard deviations away from the "
        "average daily return."
    )

    if unusual.empty:

        st.info("No unusual movements detected.")

    else:

        st.warning(
            f"{len(unusual)} unusual movements detected."
        )

        st.dataframe(
            unusual[
                ["Close", "Daily_Return", "Volume"]
            ],
            use_container_width=True
        )


# ----------------------------------
# CSV DOWNLOAD
# ----------------------------------

st.markdown("---")

st.subheader("Download Stock Analysis Report")

csv_data = stock.to_csv().encode("utf-8")

st.download_button(
    label="Download CSV Report",
    data=csv_data,
    file_name=f"{ticker}_analysis.csv",
    mime="text/csv"
)


# ----------------------------------
# FOOTER
# ----------------------------------

st.markdown("---")

st.caption(
    "BharatStock Analytics | Built using Python, "
    "Pandas, NumPy, Matplotlib and Streamlit."
)

st.caption(
    "This dashboard is for educational purposes only. "
    "It does not provide investment recommendations."
)
