"""
RealTicker – AI-Powered Stock Insights Platform
FastAPI Backend Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.stocks import router as stocks_router

app = FastAPI(
    title="RealTicker API",
    description="AI-Powered Stock Insights Platform – Provides stock data, "
                "historical prices, and AI-driven investment analysis.",
    version="1.0.0",
)

# ── CORS Middleware ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Health"])
def health_check():
    """API health check endpoint."""
    return {
        "status": "running",
        "application": "RealTicker API",
        "version": "1.0.0",
    }


# Register stock routes
app.include_router(stocks_router)