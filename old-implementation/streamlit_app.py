"""
Streamlit UI for the News Aggregator Application
Displays news with related weather and stock data
"""
import streamlit as st
from datetime import datetime, timedelta
from database import Database
from app import NewsAggregator


def parse_iso_date(date_string: str) -> datetime:
    """Parse ISO 8601 date string to datetime object"""
    try:
        # Remove 'Z' and parse
        return datetime.fromisoformat(date_string.replace('Z', '+00:00'))
    except Exception:
        return datetime.now()


def format_date(date_string: str) -> str:
    """Format date string for display"""
    dt = parse_iso_date(date_string)
    return dt.strftime("%B %d, %Y at %I:%M %p")


def display_news_card(article):
    """Display a single news article as a card"""
    with st.container():
        st.markdown("---")

        # Headline (clickable)
        st.markdown(f"### [{article['headline']}]({article['url']})")

        # Published date
        st.caption(f"📅 Published: {format_date(article['published_at'])}")

        # Description
        if article.get('description'):
            st.write(article['description'])

        # Create two columns for weather and stocks
        col1, col2 = st.columns(2)

        with col1:
            # Weather section
            st.markdown("**🌤️ Weather**")
            if article.get('weather'):
                weather = article['weather']
                st.write(f"📍 **{weather['location']}**")
                st.write(f"🌡️ {weather['temperature']:.1f}°C (feels like {weather['feels_like']:.1f}°C)")
                st.write(f"☁️ {weather['description'].title()}")
                st.write(f"💧 Humidity: {weather['humidity']}%")
            else:
                st.write("_No location data available_")

        with col2:
            # Stocks section
            st.markdown("**📈 Related Stocks**")
            if article.get('stocks') and len(article['stocks']) > 0:
                for stock in article['stocks']:
                    # Create a metric display
                    st.metric(
                        label=f"{stock['ticker']}",
                        value=f"${stock['price']:.2f}",
                        delta=None
                    )
                    if stock.get('open_price'):
                        change = stock['price'] - stock['open_price']
                        change_pct = (change / stock['open_price']) * 100
                        st.caption(f"Open: ${stock['open_price']:.2f} ({change_pct:+.2f}%)")
            else:
                st.write("_No stock data available_")


def main():
    """Main Streamlit application"""
    # Page configuration
    st.set_page_config(
        page_title="News Aggregator",
        page_icon="📰",
        layout="wide"
    )

    # Title
    st.title("📰 News Aggregator")
    st.markdown("**Top news stories with weather and stock market information**")

    # Sidebar for controls
    with st.sidebar:
        st.header("⚙️ Settings")

        # Date filter
        st.subheader("📅 Date Filter")

        # Calculate date range (past week)
        today = datetime.now().date()
        week_ago = today - timedelta(days=7)

        # Date input
        selected_date = st.date_input(
            "Select a date",
            value=today,
            min_value=week_ago,
            max_value=today,
            help="Filter news by publication date within the past week"
        )

        # Number of articles to display
        st.subheader("📊 Display Options")
        num_articles = st.slider(
            "Number of articles",
            min_value=1,
            max_value=10,
            value=5,
            help="Select how many news articles to display"
        )

        # Refresh button
        st.markdown("---")
        if st.button("🔄 Refresh Data", type="primary"):
            st.session_state['refresh'] = True

        st.markdown("---")
        st.caption("Data sources: NewsAPI, OpenWeatherMap, Tiingo")

    # Initialize or refresh data
    if 'db' not in st.session_state or st.session_state.get('refresh', False):
        with st.spinner("🔄 Fetching news, weather, and stock data for the past week..."):
            # Create new database and aggregator
            db = Database(":memory:")
            aggregator = NewsAggregator(db)

            # Fetch data for the past week
            from_date = week_ago.strftime('%Y-%m-%d')
            to_date = today.strftime('%Y-%m-%d')
            summary = aggregator.fetch_and_populate_data(
                news_count=50,  # Fetch articles across the week
                from_date=from_date,
                to_date=to_date
            )

            # Store in session state
            st.session_state['db'] = db
            st.session_state['aggregator'] = aggregator
            st.session_state['summary'] = summary
            st.session_state['refresh'] = False

            # Show success message
            st.success(f"✅ Fetched {summary['news_count']} articles, "
                      f"{summary['weather_count']} weather locations, "
                      f"and {summary['stock_count']} stock prices")

    # Get data from session state
    aggregator = st.session_state['aggregator']

    # Fetch news with related data
    news_data = aggregator.get_top_news_with_data(limit=10)

    # Filter by selected date
    filtered_news = []
    for article in news_data:
        article_date = parse_iso_date(article['published_at']).date()
        if article_date == selected_date:
            filtered_news.append(article)

    # Display results
    st.markdown("---")

    if len(filtered_news) == 0:
        st.warning(f"⚠️ No news articles found for {selected_date.strftime('%B %d, %Y')}. "
                  f"Try selecting a different date or refresh the data.")
    else:
        st.subheader(f"📰 Showing {min(num_articles, len(filtered_news))} of {len(filtered_news)} articles "
                    f"from {selected_date.strftime('%B %d, %Y')}")

        # Display articles
        for article in filtered_news[:num_articles]:
            display_news_card(article)

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center'>
        <p style='color: gray;'>
            Built with Streamlit | Data updates on refresh
        </p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
