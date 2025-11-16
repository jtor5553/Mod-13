from flask import Flask, render_template, request
import requests
import pandas as pd
import pygal
from datetime import datetime
from pygal.style import Style

app = Flask(__name__)

API_KEY = "O6QNM6A3J29T056D"
BASE_URL = "https://www.alphavantage.co/query"

def load_symbols():
    df = pd.read_csv("stocks.csv")
    if "Name" in df.columns:
        return sorted([f"{row['Symbol']} - {row['Name']}" for _, row in df.iterrows()])
    else:
        return sorted(df["Symbol"].dropna().tolist())

def fetch_data(symbol, function, interval=None):
    symbol = symbol.split(" - ")[0]
    params = {
        "function": function,
        "symbol": symbol,
        "apikey": API_KEY,
        "outputsize": "full"
    }
    if interval:
        params["interval"] = interval
    response = requests.get(BASE_URL, params=params)
    return response.json()

def process_data(json_data, start_date, end_date):
    if "Note" in json_data or "Error Message" in json_data or "Information" in json_data:
        return None
    time_key = next((k for k in json_data if "Time Series" in k), None)
    if not time_key:
        return None
    df = pd.DataFrame.from_dict(json_data[time_key], orient="index")
    df.index = pd.to_datetime(df.index)
    df = df.rename(columns=lambda c: c.strip().lower())
    df = df.rename(columns={col: col.split(". ")[1] for col in df.columns if ". " in col})
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.sort_index()
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    df = df.loc[(df.index >= start) & (df.index <= end)]
    return df if not df.empty else None

@app.route("/", methods=["GET", "POST"])
def index():
    chart_html = None
    error = None
    symbols = load_symbols()
    if request.method == "POST":
        symbol = request.form["symbol"]
        chart_type = request.form["chart_type"]
        time_option = request.form["time_option"]
        start_date = request.form["start_date"]
        end_date = request.form["end_date"]
        if end_date < start_date:
            error = "End date must be after start date."
        else:
            if time_option == "intraday":
                function = "TIME_SERIES_INTRADAY"
                interval = "60min"
            elif time_option == "daily":
                function = "TIME_SERIES_DAILY"
                interval = None
            elif time_option == "weekly":
                function = "TIME_SERIES_WEEKLY"
                interval = None
            else:
                function = "TIME_SERIES_MONTHLY"
                interval = None
            data = fetch_data(symbol, function, interval)
            df = process_data(data, start_date, end_date)
            if df is None:
                error = "No data found for that symbol or date range."
            else:
                custom_style = Style(colors=('#e74c3c', '#3498db', '#27ae60', '#f1c40f'))
                if chart_type == "line":
                    chart = pygal.Line(x_label_rotation=45, show_minor_x_labels=False, style=custom_style)
                else:
                    chart = pygal.Bar(x_label_rotation=45, show_minor_x_labels=False, style=custom_style)

                chart.title = f"{symbol} Prices ({time_option.capitalize()}) from {start_date} to {end_date}"

                if time_option == "intraday":
                    labels = list(df.index.strftime("%Y-%m-%d %H:%M"))
                else:
                    labels = list(df.index.strftime("%Y-%m-%d"))

                chart.x_labels = labels

                if len(labels) > 10:
                    chart.x_labels_major = labels[::max(1, len(labels)//10)]
                else:
                    chart.x_labels_major = labels

                if "open" in df.columns and "close" in df.columns:
                    chart.add("Open", df["open"])
                    chart.add("High", df["high"])
                    chart.add("Low", df["low"])
                    chart.add("Close", df["close"])
                else:
                    error = "Unexpected data format from API."
                chart_html = chart.render(is_unicode=True)
    return render_template("index.html", chart_html=chart_html, error=error, symbols=symbols)

if __name__ == "__main__":
    app.run(host="0.0.0.0")
