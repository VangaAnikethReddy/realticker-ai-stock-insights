# RealTicker – AI-Powered Stock Insights Platform

A full-stack web application that fetches daily stock price data, displays Top 10 stocks, analyzes 6 months of historical data using AI, and provides investment insights through a modern React frontend.

![RealTicker](https://img.shields.io/badge/RealTicker-AI%20Stock%20Insights-blue?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.9+-green?style=flat-square&logo=python)
![React](https://img.shields.io/badge/React-19-blue?style=flat-square&logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-latest-teal?style=flat-square&logo=fastapi)

---

## Features

- **Top 10 Stocks Dashboard** – View key metrics (price, change, volume, market cap)
- **6-Month Historical Charts** – Interactive area charts with 1M/3M/6M range selection
- **AI-Powered Analysis** – Trend detection, risk assessment, and investment recommendations
- **Modern Dark UI** – Premium financial dashboard design with glassmorphism effects
- **Responsive Design** – Works seamlessly on desktop and mobile

---

## Architecture

```
┌───────────────────┐         HTTP/JSON         ┌──────────────────────┐
│                   │  ◄──────────────────────►  │                     │
│   React Frontend  │     Axios (port 3000)      │   FastAPI Backend   │
│                   │                            │     (port 8000)     │
│  - Dashboard      │         REST API           │                     │
│  - Stock Detail   │  GET  /api/stocks/top10    │  - Stock Data       │
│  - Price Chart    │  GET  /api/stocks/{t}/hist │  - History Service  │
│  - AI Analysis    │  POST /api/stocks/{t}/anal │  - AI Service       │
│                   │                            │                     │
└───────────────────┘                            └──────────────────────┘
```

### Architecture Diagram

```mermaid
graph TB
    subgraph Frontend["React Frontend (Port 3000)"]
        A[Dashboard Page] --> B[Stock Table Component]
        A --> C[Hero Section]
        D[Stock Detail Page] --> E[Stock Chart - Recharts]
        D --> F[AI Analysis Card]
    end

    subgraph Backend["FastAPI Backend (Port 8000)"]
        G[Routes - stocks.py]
        H[History Service]
        I[AI Analysis Service]
        J[Stock Data - Mock Dataset]
    end

    B -->|Click Row| D
    F -->|POST /analyze| I
    E -->|GET /history| H
    B -->|GET /top10| G
    G --> J
    H --> J
    I --> H
```

---

## Tech Stack

| Layer      | Technology              | Purpose                        |
| ---------- | ----------------------- | ------------------------------ |
| Frontend   | React 19                | UI framework                   |
| Routing    | React Router DOM        | Client-side navigation         |
| Charts     | Recharts                | Interactive stock price charts |
| HTTP       | Axios                   | API communication              |
| UI Library | Material UI (optional)  | UI components                  |
| Backend    | Python FastAPI          | REST API server                |
| Validation | Pydantic                | Data models & validation       |
| Styling    | Vanilla CSS             | Custom dark theme design       |

---

## Project Structure

```
RealTicker/
├── backend/
│   ├── main.py                    # FastAPI entry point with CORS
│   ├── requirements.txt           # Python dependencies
│   ├── data/
│   │   ├── __init__.py
│   │   └── stock_data.py          # Mock dataset (10 stocks)
│   ├── models/
│   │   ├── __init__.py
│   │   └── stock.py               # Pydantic models
│   ├── routes/
│   │   ├── __init__.py
│   │   └── stocks.py              # API route handlers
│   └── services/
│       ├── __init__.py
│       ├── ai_service.py          # AI analysis engine
│       └── history_service.py     # 6-month history generator
│
├── frontend/
│   └── frontend/
│       ├── public/
│       │   └── index.html
│       ├── src/
│       │   ├── index.js            # App entry point
│       │   ├── index.css           # Global design system
│       │   ├── App.js              # Root component with routes
│       │   ├── App.css
│       │   ├── services/
│       │   │   └── api.js          # Axios API client
│       │   ├── components/
│       │   │   ├── Navbar/
│       │   │   ├── StockTable/
│       │   │   ├── StockChart/
│       │   │   └── AnalysisCard/
│       │   └── pages/
│       │       ├── Dashboard/
│       │       └── StockDetail/
│       └── package.json
│
└── README.md
```

---

## Setup & Installation

### Prerequisites

- **Python 3.9+** with pip
- **Node.js 18+** with npm

### 1. Backend Setup

```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn main:app --reload
```

The API will be available at: **http://127.0.0.1:8000**

Swagger docs: **http://127.0.0.1:8000/docs**

### 2. Frontend Setup

```bash
cd frontend/frontend

# Install dependencies
npm install

# Start development server
npm start
```

The app will open at: **http://localhost:3000**

---

## API Endpoints

### `GET /api/stocks/top10`

Returns the top 10 stocks with basic information.

**Response:**
```json
{
  "stocks": [
    {
      "ticker": "AAPL",
      "company": "Apple Inc.",
      "price": 185.40,
      "change": "+1.2%",
      "volume": "78M",
      "market_cap": "2.87T"
    }
  ],
  "total": 10
}
```

### `GET /api/stocks/{ticker}/history`

Returns 6 months of simulated daily OHLCV data.

**Response:**
```json
{
  "ticker": "AAPL",
  "company": "Apple Inc.",
  "history": [
    {
      "date": "2025-10-09",
      "open": 165.00,
      "high": 166.82,
      "low": 163.41,
      "close": 165.34,
      "volume": 45230000
    }
  ],
  "total_days": 128
}
```

### `POST /api/stocks/{ticker}/analyze`

Runs AI analysis on the stock's 6-month history.

**Response:**
```json
{
  "ticker": "AAPL",
  "company": "Apple Inc.",
  "trend": "Upward",
  "trend_description": "Apple Inc. has shown a consistent upward trajectory...",
  "risk_level": "Medium",
  "risk_description": "Apple Inc. carries moderate risk with annualised volatility of 28.5%...",
  "suggested_action": "Buy – Long-term Investment",
  "action_description": "Apple Inc. shows positive momentum with manageable risk...",
  "volatility": "Moderate (28.5%)",
  "six_month_return": "+12.4%",
  "average_volume": "42.5M",
  "support_level": 178.32,
  "resistance_level": 192.15,
  "summary": "Over the past 6 months, Apple Inc. (AAPL) has exhibited an upward trend...",
  "disclaimer": "This is AI-generated analysis and not financial advice."
}
```

---

## AI Analysis Engine

The AI analysis service performs statistical analysis on 6 months of OHLCV data:

| Method                  | Technique                                        |
| ----------------------- | ------------------------------------------------ |
| **Trend Detection**     | Linear regression slope on closing prices        |
| **Volatility**          | Annualised standard deviation of daily log-returns |
| **Risk Assessment**     | Composite score from volatility + return metrics |
| **Support/Resistance**  | Min/max of recent 30-day closing prices (±2%)    |
| **Action Recommendation** | Decision matrix based on trend × risk level    |

### Historical Data Simulation

6 months of daily prices are generated using **Geometric Brownian Motion**:

```
price(t+1) = price(t) × exp((μ - σ²/2)Δt + σ√Δt × Z)
```

Where μ = trend bias, σ = volatility, Z = standard normal random variable.

---

## LLM / AI Approach

This implementation uses a **statistical analysis engine** that performs:

1. **Linear regression** for trend identification
2. **Log-return volatility** calculation (annualised)
3. **Risk scoring** based on volatility and returns
4. **Support/resistance** level detection
5. **Rule-based investment recommendations**

> **Note:** For HuggingFace LLM integration, the `POST /api/stocks/{ticker}/analyze` endpoint can be extended to call a HuggingFace model (e.g., `mistralai/Mistral-7B-Instruct`) with the historical price data as a prompt. The current implementation provides deterministic, reproducible analysis without requiring external API keys.

---

## Disclaimer

⚠️ **This is AI-generated analysis and not financial advice.** The data shown is simulated and should not be used for actual investment decisions.

---

## License

This project is built for educational and hackathon purposes.
