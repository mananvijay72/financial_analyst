from agents.orchestrator_agent import OrchestratorAgent
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from dotenv import load_dotenv
import os

load_dotenv()
model = os.getenv('gemini_model')

router = APIRouter()

class AskRequest(BaseModel):
    prompt: str

class AskResponse(BaseModel):
    analysis: str
    is_portfolio_balance: bool = False
    data: dict = None

orchestrator = OrchestratorAgent()


@router.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest):
    try:
        # For portfolio balancing, pass the portfolio; for demo, use a static one if needed
        # Example:
        # lower case for yahoo finance api
        # portfolio_json = [
        #   {"symbol": "AAPL", "quantity": 5},
        #   {"symbol": "BTC/USDT", "quantity": 0.01},
        #   {"symbol": "MSFT", "quantity": 2}
        # ] if user wants balancing else None
        portfolio_json = None
        if "balance" in request.prompt.lower():
            portfolio_json = [
                {"symbol": "AAPL", "quantity": 5},
                {"symbol": "BTC/USDT", "quantity": 0.01},
                {"symbol": "NVDA", "quantity": 2}
            ]
        data, is_portfolio_balance, analysis = orchestrator.handle_query(
            prompt=request.prompt,
            portfolio_json=portfolio_json
        )
        if analysis is None:
            raise HTTPException(status_code=400, detail="No quantitative event detected.")
        data_json = data if isinstance(data, dict) else (data.to_dict() if data is not None else None)
        return AskResponse(analysis=analysis.text if hasattr(analysis, "text") else analysis, data=data_json, is_portfolio_balance=is_portfolio_balance)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))