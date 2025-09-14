from agents.news_fetcher import NewsAnalyzer
from agents.technical_analyst import TechnicalAnalyst
from model.event_extraction import EventExtraction
from google.genai import types
from tools.quant_function import QuantFunctions
from datetime import datetime, timedelta
from llm.llm_client import LLMClient
from llm.function_calling import FunctionCalling







class EventAnalyzer:

    def __init__(self):
        self.client = LLMClient()
        self.model = "gemini-2.5-flash"
        self.func_caller = FunctionCalling()
        self.news_analyzer = NewsAnalyzer()
        self.technical_analyst = TechnicalAnalyst()    

    def analyze_event(self, prompt: str):
        response = self.client.generate_content(
            model= self.model,
            contents=f"Analyze if the text describes a quantitative (stock and crypto related) event: {prompt}",
            config={
                "response_mime_type": "application/json",
                "response_schema": EventExtraction,
            },
        )
        return response


    def extract_event(self, prompt: str):
        response = self.analyze_event(prompt)

        # Use instantiated objects.
        event = EventExtraction.model_validate_json(response.text)
        print(f"is_quant: {event.is_quant}")
        print(f"confidence_score: {event.confidence_score}")

        if not event.is_quant or  event.confidence_score < 0.7:
            return None
        
        tools = types.Tool(function_declarations= QuantFunctions.FUNCTIONS)
        config = types.GenerateContentConfig(tools=[tools])

        current_date = datetime.now()


        # Define user prompt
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

        # Send request with function declarations
        response = self.client.generate_content(
            model=self.model,
            contents=contents,
            config=config,
        )

        #print('response:', response)

        func_name = response.candidates[0].content.parts[0].function_call.name
        args = response.candidates[0].content.parts[0].function_call.args


        data = self.func_caller.call_function(func_name, args)

        news_sentiment, aggregated_sentiment = self.news_analyzer.fetch_news_sentiment(symbol=args.get("symbol", ""), max_articles=10)
        print(f"Aggregated news sentiment: {aggregated_sentiment}")

        tech_analysis = self.technical_analyst.analyze(price_data=data)
        #print(f"Technical analysis: {tech_analysis}")
        

        return self.analyze_quant_data(prompt, data, news_sentiment, aggregated_sentiment, tech_analysis)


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
        """

        return self.client.generate_content(
            model=self.model,
            contents=prompt,
            config={"response_mime_type": "text/plain"},
        )
       


if __name__ == "__main__":
    analyzer = EventAnalyzer()
    # prompt = "Apple's stock surged by 5% after the launch of the new iPhone."
    # prompt = "The weather is nice today."
    prompt = "Analysis on uco bank share price (UCOBANK.NS). Is it good time to buy?"
    print(analyzer.extract_event(prompt))