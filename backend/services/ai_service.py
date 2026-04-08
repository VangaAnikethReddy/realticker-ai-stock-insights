"""
AI Analysis Service for stock data.
Performs statistical analysis on 6 months of historical price data
and generates human-readable investment insights using HuggingFace LLM.
"""
import math
import os
import json
import requests
from typing import List, Dict

# Try to load HF Token from environment variables
HF_API_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2"
HF_TOKEN = os.getenv("HUGGINGFACE_API_KEY", "") # e.g. "hf_xxxxx"

def analyze_stock(ticker: str, company: str, history: List[dict]) -> dict:
    """
    Analyze 6 months of stock history and produce investment insights.
    First tries HuggingFace LLM, falls back to deterministic statistical analysis.
    """
    if not history or len(history) < 10:
        return {
            "error": "Insufficient historical data for analysis",
            "ticker": ticker,
        }

    closes = [day["close"] for day in history]
    volumes = [day["volume"] for day in history]
    n = len(closes)

    # ── Statistical Baseline ──
    x_mean = (n - 1) / 2.0
    y_mean = sum(closes) / n
    numerator = sum((i - x_mean) * (closes[i] - y_mean) for i in range(n))
    denominator = sum((i - x_mean) ** 2 for i in range(n))
    slope = numerator / denominator if denominator != 0 else 0
    normalised_slope = slope / y_mean if y_mean != 0 else 0

    if normalised_slope > 0.002:
        stat_trend = "Upward"
    elif normalised_slope < -0.002:
        stat_trend = "Downward"
    else:
        stat_trend = "Sideways"

    log_returns = []
    for i in range(1, n):
        if closes[i] > 0 and closes[i - 1] > 0:
            log_returns.append(math.log(closes[i] / closes[i - 1]))

    if log_returns:
        mean_return = sum(log_returns) / len(log_returns)
        variance = sum((r - mean_return) ** 2 for r in log_returns) / len(log_returns)
        daily_vol = math.sqrt(variance)
        annual_vol = daily_vol * math.sqrt(252)
    else:
        daily_vol = 0
        annual_vol = 0

    if annual_vol < 0.20:
        vol_label = "Low"
    elif annual_vol < 0.40:
        vol_label = "Moderate"
    else:
        vol_label = "High"
        
    six_month_return = (closes[-1] - closes[0]) / closes[0] * 100
    
    risk_score = annual_vol * 100
    if six_month_return < -10:
        risk_score += 15
    elif six_month_return < 0:
        risk_score += 5

    if risk_score < 20:
        stat_risk = "Low"
    elif risk_score < 40:
        stat_risk = "Medium"
    else:
        stat_risk = "High"

    recent_closes = closes[-30:] if len(closes) >= 30 else closes
    support_level = round(min(recent_closes) * 0.98, 2)
    resistance_level = round(max(recent_closes) * 1.02, 2)

    avg_volume = int(sum(volumes) / len(volumes)) if volumes else 0
    if avg_volume >= 1_000_000_000:
        avg_volume_str = f"{avg_volume / 1_000_000_000:.1f}B"
    elif avg_volume >= 1_000_000:
        avg_volume_str = f"{avg_volume / 1_000_000:.1f}M"
    elif avg_volume >= 1_000:
        avg_volume_str = f"{avg_volume / 1_000:.1f}K"
    else:
        avg_volume_str = str(avg_volume)

    # Base output (deterministic fallback)
    output = generate_fallback_analysis(
        ticker, company, stat_trend, stat_risk,
        annual_vol, vol_label, six_month_return,
        support_level, resistance_level, avg_volume_str, closes
    )

    # ── HuggingFace LLM Call ──
    # We provide a concise summary for the model to "analyze"
    prompt = f"""[INST] Analyze the following 6 months stock price data for {company} ({ticker}).
Start price: ${closes[0]:.2f}
End price: ${closes[-1]:.2f}
6-month Return: {six_month_return:+.1f}%
Annualized Volatility: {annual_vol:.1%}
Average Volume: {avg_volume_str}
Support Level: ${support_level:.2f}
Resistance Level: ${resistance_level:.2f}

Identify trend, volatility, and provide investment guidance for a beginner.
Return ONLY a valid JSON object matching exactly this schema, without markdown formatting or other text:
{{
  "trend": "Upward" | "Downward" | "Sideways",
  "trend_description": "String explaining trend... (max 3 sentences)",
  "risk_level": "Low" | "Medium" | "High",
  "risk_description": "String explaining risk... (max 3 sentences)",
  "suggested_action": "Long-term Investment" | "Short-term Watch" | "Avoid",
  "action_description": "String explaining action... (max 3 sentences)",
  "summary": "String summarizing the overall analysis... (max 3 sentences)"
}} [/INST]"""

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    if HF_TOKEN:
        headers["Authorization"] = f"Bearer {HF_TOKEN}"

    try:
        # Give a small timeout
        response = requests.post(
            HF_API_URL, 
            headers=headers, 
            json={
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 512,
                    "temperature": 0.2,
                    "return_full_text": False
                }
            },
            timeout=8
        )
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                generated_text = result[0].get("generated_text", "")
                
                # Try to parse JSON from response
                try:
                    # Clean up the output to find JSON
                    json_str = generated_text[generated_text.find("{"):generated_text.rfind("}")+1]
                    llm_data = json.loads(json_str)
                    
                    # Update output with LLM data, keeping some statistics
                    output["trend"] = llm_data.get("trend", stat_trend)
                    output["trend_description"] = llm_data.get("trend_description", output["trend_description"])
                    output["risk_level"] = llm_data.get("risk_level", stat_risk)
                    output["risk_description"] = llm_data.get("risk_description", output["risk_description"])
                    output["suggested_action"] = llm_data.get("suggested_action", output["suggested_action"])
                    output["action_description"] = llm_data.get("action_description", output["action_description"])
                    output["summary"] = llm_data.get("summary", output["summary"])
                except json.JSONDecodeError:
                    pass # Fallback to deterministic
    except Exception as e:
        print(f"HF API Failed: {e}")
        pass # Handle gracefully and return deterministic fallback

    return output

def generate_fallback_analysis(
    ticker, company, trend, risk_level, annual_vol, vol_label,
    six_month_return, support_level, resistance_level, avg_volume_str, closes
):
    """Fallback generator avoiding repeated code"""
    
    # ── Trend ──
    if trend == "Upward":
        trend_desc = f"{company} has shown a consistent upward trajectory over the past 6 months. The stock price has gained approximately {((closes[-1] - closes[0]) / closes[0] * 100):.1f}% during this period, indicating strong bullish momentum driven by positive market sentiment."
    elif trend == "Downward":
        trend_desc = f"{company} has experienced a downward trend over the past 6 months. The stock price has declined approximately {((closes[-1] - closes[0]) / closes[0] * 100):.1f}% during this period, suggesting bearish pressure and potential headwinds."
    else:
        trend_desc = f"{company} has been trading in a relatively narrow range over the past 6 months. The price movement of {((closes[-1] - closes[0]) / closes[0] * 100):.1f}% suggests consolidation, with the market awaiting a catalyst for a breakout."

    # ── Risk ──
    if risk_level == "Low":
        risk_desc = f"{company} exhibits low risk characteristics with annualised volatility of {annual_vol:.1%}. The stock shows stable price movements, making it suitable for conservative investors seeking steady returns with minimal downside exposure."
    elif risk_level == "Medium":
        risk_desc = f"{company} carries moderate risk with annualised volatility of {annual_vol:.1%}. While the stock shows reasonable stability, investors should monitor market conditions and maintain appropriate position sizing for risk management."
    else:
        risk_desc = f"{company} presents elevated risk with annualised volatility of {annual_vol:.1%}. The stock exhibits significant price swings, requiring active monitoring and potentially smaller position sizes to manage downside risk effectively."

    # ── Suggested Action ──
    if trend == "Upward" and risk_level == "Low":
        action = "Strong Buy – Long-term Investment"
        action_desc = f"Based on {company}'s strong upward trend and low risk profile, this stock is well-suited for long-term investment. Consider building a position gradually using dollar-cost averaging to benefit from continued growth momentum."
    elif trend == "Upward" and risk_level == "Medium":
        action = "Buy – Long-term Investment"
        action_desc = f"{company} shows positive momentum with manageable risk. Consider a long-term position with appropriate stop-loss levels near the support at ${support_level:.2f}. Monitor quarterly earnings for sustained growth confirmation."
    elif trend == "Upward" and risk_level == "High":
        action = "Cautious Buy – Short-term Watch"
        action_desc = f"While {company} shows upward momentum, its high volatility warrants caution. Consider smaller positions with tight risk management. Set stop-loss orders and take partial profits near resistance at ${resistance_level:.2f}."
    elif trend == "Sideways" and risk_level != "High":
        action = "Hold – Short-term Watch"
        action_desc = f"{company} is consolidating in a range. Wait for a clear breakout above ${resistance_level:.2f} before adding to positions. Current holders should maintain positions while monitoring for directional signals."
    elif trend == "Downward" and risk_level == "High":
        action = "Avoid – High Risk"
        action_desc = f"{company} is in a downward trend with high volatility, presenting significant risk. It is advisable to avoid new positions until the trend stabilises. Existing holders should consider reducing exposure and setting protective stop-losses."
    elif trend == "Downward":
        action = "Caution – Short-term Watch"
        action_desc = f"{company} is experiencing downward pressure. Exercise caution with new positions. Watch for potential reversal signals near support at ${support_level:.2f}. Consider waiting for trend confirmation before investing."
    else:
        action = "Hold – Monitor Closely"
        action_desc = f"Given the current market conditions for {company}, maintaining existing positions while closely monitoring price action is recommended. Look for clear trend signals before making significant portfolio changes."

    summary = (
        f"Over the past 6 months, {company} ({ticker}) has exhibited a {trend.lower()} trend "
        f"with a {six_month_return:+.1f}% return. The stock shows {vol_label.lower()} volatility "
        f"(annualised: {annual_vol:.1%}) and carries a {risk_level.lower()} risk rating. "
        f"Key support is at ${support_level:.2f} and resistance at ${resistance_level:.2f}. "
        f"Average daily trading volume stands at {avg_volume_str}."
    )

    return {
        "ticker": ticker,
        "company": company,
        "trend": trend,
        "trend_description": trend_desc,
        "risk_level": risk_level,
        "risk_description": risk_desc,
        "suggested_action": action,
        "action_description": action_desc,
        "volatility": f"{vol_label} ({annual_vol:.1%})",
        "six_month_return": f"{six_month_return:+.1f}%",
        "average_volume": avg_volume_str,
        "support_level": support_level,
        "resistance_level": resistance_level,
        "summary": summary,
        "disclaimer": "This is AI-generated analysis and not financial advice.",
    }
