from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from agents.news_fetcher import NewsAnalyzer
from agents.technical_analyst import TechnicalAnalyst
from model.intent_extraction import IntentExtraction
from google.genai import types
from tools.quant_function import QuantFunctions
from datetime import datetime
from llm.llm_client import LLMClient
from llm.function_calling import FunctionCalling
from dotenv import load_dotenv
import os

load_dotenv()
model = os.getenv('gemini_model')

router = APIRouter()

class AskRequest(BaseModel):
    prompt: str

class AskResponse(BaseModel):
    analysis: str
    data: dict = None

class EventAnalyzer:
    def __init__(self):
        self.client = LLMClient()
        self.model = model
        self.func_caller = FunctionCalling()
        self.news_analyzer = NewsAnalyzer()
        self.technical_analyst = TechnicalAnalyst()    

    def analyze_event(self, prompt: str):
        response = self.client.generate_content(
            model= self.model,
            contents=f"Analyze if the text describes a quantitative (stock and crypto related) event: {prompt}",
            config={
                "response_mime_type": "application/json",
                "response_schema": IntentExtraction,
            },
        )
        return response

    def extract_event(self, prompt: str):
        response = self.analyze_event(prompt)
        event = IntentExtraction.model_validate_json(response.text)
        if not event.is_quant or event.confidence_score < 0.7:
            return None
        
        tools = types.Tool(function_declarations= QuantFunctions.FUNCTIONS)
        config = types.GenerateContentConfig(tools=[tools])
        current_date = datetime.now()
        contents = [ 
            types.Content(
                role="user",
                parts=[types.Part(text="You are a financial assistant that can call functions to fetch stock or crypto data."
                                        "When the user asks about a stock/crypto (e.g., 'Is it good time to buy?'), "
                                        "first call the appropriate tool to get OHLC data. Also fetch the latest correct ticker."
                                        "If parameters are missing, assume defaults like: crypto→USDT pair, stock→past 1 year, timeframe=1d."
                            f"current_date: {current_date}, **user prompt:** {prompt}")]
            )
        ]
        response = self.client.generate_content(
            model=self.model,
            contents=contents,
            config=config,
        )
        func_name = response.candidates[0].content.parts[0].function_call.name
        args = response.candidates[0].content.parts[0].function_call.args
        data = self.func_caller.call_function(func_name, args)
        news_sentiment, aggregated_sentiment = self.news_analyzer.fetch_news_sentiment(symbol=args.get("symbol", ""), max_articles=10)
        tech_analysis = self.technical_analyst.analyze(price_data=data)
        return data, self.analyze_quant_data(prompt, data, news_sentiment, aggregated_sentiment, tech_analysis)

    def analyze_quant_data(self, user_prompt, data, news_sentiment, aggregated_sentiment, tech_analysis):
        prompt  = f"""
        You are a financial analyst AI combining quantitative, technical, and sentiment data.

        **User Prompt:** {user_prompt}

        **Market Data (last 5 records):**
        {data.head().to_dict()}

        **Technical Indicators:**
        - Moving Average (MA): {tech_analysis.get("Moving Average", 'N/A')}
        - Relative Strength Index (RSI): {tech_analysis.get("Relative Strength Index", 'N/A')}
        - Value at Risk (VaR): {tech_analysis.get("Value at Risk", 'N/A')}

        **News Sentiment:**
        - Individual sentiments: {news_sentiment[:3]} ... (showing first 3 for context)
        - Aggregated sentiment: {aggregated_sentiment}

        **Task:**
        1. Provide a concise summary of the current market condition.  
        2. Identify whether sentiment and technical signals align or diverge.  
        3. Suggest potential short-term actions (buy, hold, sell, watch).  
        4. Mention key risks/uncertainties.
        5. Mention final outcome

        """
        return self.client.generate_content(
            model=self.model,
            contents=prompt,
            config={"response_mime_type": "text/plain"},
        )

analyzer = EventAnalyzer()

@router.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest):
    try:
        data, analysis_result = analyzer.extract_event(request.prompt)
        if analysis_result is None:
            raise HTTPException(status_code=400, detail="No quantitative event detected.")
        data_json = data.to_dict() if data is not None else None
        return AskResponse(analysis=analysis_result.text, data=data_json)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))