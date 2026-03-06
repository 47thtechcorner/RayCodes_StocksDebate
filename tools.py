import yfinance as yf
from crewai.tools import tool

class StockTools:
    @tool("fetch_stock_data")
    def fetch_stock_data(ticker: str):
        """
        Fetches real-time stock price and company info for a given ticker.
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # Extract key details
            price = info.get('currentPrice', 'N/A')
            change = info.get('regularMarketChangePercent', 'N/A')
            summary = info.get('longBusinessSummary', 'N/A')[:500] # Limit summary length
            market_cap = info.get('marketCap', 'N/A')
            
            return f"Stock: {ticker}\nPrice: ${price}\n1-Day Change: {change}%\nMarket Cap: ${market_cap}\nSummary: {summary}..."
        except Exception as e:
            return f"Error fetching data for {ticker}: {str(e)}"

    @tool("fetch_stock_news")
    def fetch_stock_news(ticker: str):
        """
        Fetches the latest news headlines for a given stock ticker.
        """
        try:
            stock = yf.Ticker(ticker)
            news = stock.news[:5] # Get top 5 news items
            news_text = ""
            for item in news:
                title = item.get('title', 'No Title')
                publisher = item.get('publisher', 'Unknown')
                news_text += f"- {title} (Source: {publisher})\n"
            return f"Latest news for {ticker}:\n{news_text}"
        except Exception as e:
            return f"Error fetching news for {ticker}: {str(e)}"
