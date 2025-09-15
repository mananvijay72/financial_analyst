from pydantic import BaseModel
from llm.llm_client import LLMClient
from llm.function_calling import FunctionCalling
from agents.news_fetcher import NewsAnalyzer
from agents.technical_analyst import TechnicalAnalyst
from agents.portfolio_balancer import PortfolioBalancer
from model.intent_extraction import IntentExtraction
from tools.quant_function import QuantFunctions
from datetime import datetime
from google.genai import types
import pandas as pd
import os


class OrchestratorAgent:
    def __init__(self, model=None):
        self.client = LLMClient()
        self.model = model or os.getenv('gemini_model')
        self.func_caller = FunctionCalling()
        self.news_analyzer = NewsAnalyzer()
        self.technical_analyst = TechnicalAnalyst()
        self.portfolio_balancer = PortfolioBalancer()

    def classify_intent(self, prompt: str) -> IntentExtraction:
        """
        Use the LLM to extract whether this is a quant event and/or portfolio balancing.
        """
        resp = self.client.generate_content(
            model=self.model,
            contents=(
                f"Is the following user prompt a quantitative finance event or portfolio balancing request?\n"
                f"Classify as: is_quant (bool), is_balancing (bool), confidence_score (0-1):\nPrompt: {prompt}"
            ),
            config={
                "response_mime_type": "application/json",
                "response_schema": IntentExtraction,
            },
        )
        return IntentExtraction.model_validate_json(resp.text)

    def handle_query(self, prompt: str, portfolio_json: list = None):
        """
        Master method: routes the incoming prompt based on intent.
        'portfolio_json' is required if intent is balancing.
        """
        intent = self.classify_intent(prompt)
        print('Classified intent:', intent)
        if not intent.is_quant or intent.confidence_score < 0.7:
            return None, "Prompt is not a quantitative finance task."
        if intent.is_balancing:
            # Call balancer with user portfolio (dummy or real)
            if not portfolio_json:
                raise ValueError("Portfolio JSON required for balancing.")
            result = self.portfolio_balancer.rebalance(portfolio_json)
            # Optionally, use LLM to pretty-format result/report
            summary = self.summarize_balancer_result(prompt, result)
            print('Balancing result:', result)
            return result, True , summary
        else:
            # Fallback to original quant analysis/report flow
            return self.handle_quant_report(prompt)

    def handle_quant_report(self, prompt: str):
        
        tools = types.Tool(function_declarations=QuantFunctions.FUNCTIONS)
        config = types.GenerateContentConfig(tools=[tools])
        current_date = datetime.now()
        contents = [ 
            types.Content(
                role="user",
                parts=[
                    types.Part(
                        text="You are a financial assistant that can call functions to fetch stock or crypto data."
                        "When the user asks about a stock/crypto (e.g., 'Is it good time to buy?'), "
                        "first call the appropriate tool to get OHLC data. Also fetch the latest correct ticker."
                        "If parameters are missing, assume defaults like: crypto→USDT pair, stock→past 1 year, timeframe=1d."
                        f"current_date: {current_date}, **user prompt:** {prompt}"
                    )
                ]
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
        news_sentiment, aggregated_sentiment = self.news_analyzer.fetch_news_sentiment(
            symbol=args.get("symbol", ""), max_articles=10
        )
        tech_analysis = self.technical_analyst.analyze(price_data=data)
        # Move the LLM "explain" logic here as well
        return data, False, self.explain_quant_report(prompt, data, news_sentiment, aggregated_sentiment, tech_analysis)

    def explain_quant_report(self, user_prompt, data, news_sentiment, aggregated_sentiment, tech_analysis):
        prompt  = f"""
        You are a financial analyst AI combining quantitative, technical, and sentiment data.

        **User Prompt:** {user_prompt}
        **Market Data (last 5 records):** {data.head().to_dict()}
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

    def summarize_balancer_result(self, user_prompt, result):
        """
        Optionally, use the LLM to summarize balancing output for user clarity.
        """
        prompt = f"""
        You are a portfolio manager AI.
        User prompt: {user_prompt}
        Portfolio value: {result['total_portfolio_value']}
        Rebalance plan:
        {result['plan']}
        Return a human-readable summary of the buy/sell/hold actions and their reasoning in plain English.
        """
        return self.client.generate_content(
            model=self.model,
            contents=prompt,
            config={"response_mime_type": "text/plain"},
        )
