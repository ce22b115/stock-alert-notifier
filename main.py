import requests
import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import os


load_dotenv()

STOCK_NAME = "TSLA"
COMPANY_NAME = "Tesla Inc"

NEWS_API_KEY = os.getenv("NEWS_API_KEY")
STOCK_API_KEY = os.getenv("STOCK_API_KEY")
USER_EMAIL = os.getenv("USER_EMAIL")
USER_PASSWORD = os.getenv("USER_PASSWORD")

STOCK_ENDPOINT = "https://www.alphavantage.co/query"
NEWS_ENDPOINT = "https://newsapi.org/v2/everything"


stock_params = {
    "function": "TIME_SERIES_DAILY",
    "symbol": STOCK_NAME,
    "apikey": STOCK_API_KEY
}

response = requests.get(STOCK_ENDPOINT, params=stock_params)
data = response.json()["Time Series (Daily)"]


sorted_dates = sorted(data.keys(), reverse=True)
latest_date = sorted_dates[0]
previous_date = sorted_dates[1]

latest_close = float(data[latest_date]["4. close"])
previous_close = float(data[previous_date]["4. close"])


difference = latest_close - previous_close
diff_percent = (abs(difference) / previous_close) * 100


if diff_percent > 5:
    news_params = {
        "apiKey": NEWS_API_KEY,
        "qInTitle": COMPANY_NAME,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 3
    }

    news_response = requests.get(NEWS_ENDPOINT, params=news_params)
    articles = news_response.json()["articles"][:3]

    formatted_articles = [
        f"Headline: {article['title']}\n\nBrief: {article['description']}" for article in articles
    ]

   
    with smtplib.SMTP("smtp.gmail.com", 587) as connect:
        connect.starttls()
        connect.login(USER_EMAIL, USER_PASSWORD)

        for article in formatted_articles:
            msg = MIMEMultipart()
            msg["Subject"] = f"{STOCK_NAME} Stock Alert 🚨"
            msg["From"] = USER_EMAIL
            msg["To"] = USER_EMAIL
            msg.attach(MIMEText(article, "plain"))
            connect.sendmail(USER_EMAIL, USER_EMAIL, msg.as_string())
