# Financial Analysis Assistant

A full-stack AI-powered assistant for quantitative financial analysis, technical indicators, news sentiment, and portfolio balancing. Built with FastAPI, Gemini LLM, and a modern HTML frontend.

## Features

- **LLM-powered analysis**: Uses Google Gemini for intent extraction and report generation.
- **Market data**: Fetches OHLCV for stocks (Yahoo Finance) and crypto (Binance via ccxt).
- **Technical indicators**: Computes Moving Average, RSI, and Value at Risk.
- **News sentiment**: Analyzes recent news for sentiment using transformers.
- **Portfolio balancing**: Suggests buy/sell actions for optimal allocation.
- **Frontend**: Responsive HTML dashboard with Plotly charts.


## Demo

![Application Demo](demo/report.png)
![Application-chart Demo](demo/chart.png)

## Project Structure

- `main.py` – FastAPI server entrypoint
- `api/` – API routes
- `agents/` – Data fetchers, technical analysis, news, orchestrator, portfolio balancer
- `llm/` – LLM client and function calling
- `model/` – Intent extraction schema
- `tools/` – Quantitative function definitions
- `frontend/` – HTML dashboard
- `tests/` – Unit tests

## Getting Started

### Prerequisites

- Python 3.11+
- Docker (optional)

### Setup

1. **Clone the repo**  
   `git clone <your-repo-url>`

2. **Install dependencies**  
   `pip install -r requirements.txt`

3. **Set up environment variables**  
   Create a `.env` file (see example below):

   ```
   gemini_api_key='YOUR_GEMINI_API_KEY'
   gemini_model='gemini-2.5-pro'
   ```

4. **Run the server**  
   `python main.py`

   Or with Docker:

   ```
   docker build -t financial-assistant .
   docker run -p 8000:8000 financial-assistant
   ```

5. **Open the frontend**  
   Open `frontend/app.html` in your browser.

## API

- **POST `/ask`**  
  Request:
  ```json
  { "prompt": "Should I buy AAPL now?" }
  ```
  Response:
  ```json
  {
    "analysis": "...",
    "is_portfolio_balance": false,
    "data": { ... }
  }
  ```

## Authors

- Manan Vijay