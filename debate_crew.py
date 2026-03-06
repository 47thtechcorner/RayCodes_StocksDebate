import json
import os
import sys
from crewai import Agent, Task, Crew, Process, LLM
from tools import StockTools

# Force UTF-8 encoding for Windows terminal
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# Load configuration
with open('config.json', 'r') as f:
    config = json.load(f)

ticker = config['stock_ticker']
base_url = config['ollama_base_url']
os.environ["OPENAI_API_KEY"] = "NA"

# Helper to create LLM with "thinking disabled" and streaming enabled for speed
def create_llm(model_name):
    return LLM(
        model=f"ollama/{model_name}",
        base_url=base_url,
        timeout=300, # Increased timeout to handle data fetching safely
        streaming=True, # Enable real-time streaming
        extra_body={
            "think": False # Explicitly bypass the reasoning engine for Qwen models
        }
    )

# Initialize LLMs
bull_llm = create_llm(config['agents']['bull']['model'])
bear_llm = create_llm(config['agents']['bear']['model'])
moderator_llm = create_llm(config['agents']['moderator']['model'])

# Define Agents
bull_agent = Agent(
    role=config['agents']['bull']['role'],
    goal=config['agents']['bull']['goal'].format(stock_ticker=ticker),
    backstory=(
        f"You are a high-conviction growth investor. You believe in the long-term potential of {ticker}. "
        "Your responses must be direct, data-driven, and persuasive. "
        "IMPORTANT: DO NOT use any <thought> tags or provide internal reasoning. Go straight to your points."
    ),
    llm=bull_llm,
    verbose=True,
    allow_delegation=False,
    tools=[StockTools.fetch_stock_data, StockTools.fetch_stock_news]
)

bear_agent = Agent(
    role=config['agents']['bear']['role'],
    goal=config['agents']['bear']['goal'].format(stock_ticker=ticker),
    backstory=(
        f"You are a cautious value investor and risk analyst. You see the cracks in the bull case for {ticker}. "
        "You focus on valuation, competition, and macroeconomic headwinds. "
        "IMPORTANT: DO NOT use any <thought> tags or provide internal reasoning. Go straight to your points."
    ),
    llm=bear_llm,
    verbose=True,
    allow_delegation=False,
    tools=[StockTools.fetch_stock_data, StockTools.fetch_stock_news]
)

moderator_agent = Agent(
    role=config['agents']['moderator']['role'],
    goal=config['agents']['moderator']['goal'].format(stock_ticker=ticker),
    backstory=(
        f"You are a seasoned Chief Investment Officer. Your job is to listen to both sides and cut through the noise. "
        "You demand evidence and clear logic from both the Bull and the Bear. "
        "IMPORTANT: DO NOT use any <thought> tags or provide internal reasoning. Go straight to your verdict."
    ),
    llm=moderator_llm,
    verbose=True,
    allow_delegation=False
)

# Define Tasks
# Task 1: Research and Bull Case
bull_task = Task(
    description=(
        f"Research current data for {ticker} using the provided tools. "
        "Present the strongest possible Bull case for the stock right now. Use recent news and price action."
    ),
    expected_output="A list of 3-5 bullet points justifying a 'Strong Buy' rating based on current data.",
    agent=bull_agent
)

# Task 2: Counter-Research and Bear Case
bear_task = Task(
    description=(
        f"Analyze the same data for {ticker}. Provide a rebuttal to the Bull case. "
        "Highlight the biggest risks and why investors should be cautious or sell."
    ),
    expected_output="A list of 3-5 bullet points justifying a 'Sell' or 'Hold' rating, directly addressing the Bull's points.",
    agent=bear_agent,
    context=[bull_task]
)

# Task 3: Final Verdict
moderation_task = Task(
    description=(
        f"Review the arguments from both analysts for {ticker}. Weigh the pros and cons. "
        "Provide a final summary and a 'Buy', 'Sell', or 'Hold' recommendation for the next 12 months."
    ),
    expected_output="A balanced summary and a final recommendation with a clear 'Why'.",
    agent=moderator_agent,
    context=[bull_task, bear_task]
)

# Instantiate the Crew
debate_crew = Crew(
    agents=[bull_agent, bear_agent, moderator_agent],
    tasks=[bull_task, bear_task, moderation_task],
    process=Process.sequential, # One after another for a clear debate flow
    verbose=True
)

if __name__ == "__main__":
    print(f"## Commencing Stock Debate for: {ticker}")
    print("------------------------------------------")
    result = debate_crew.kickoff()
    
    print("\n\n##########################################")
    print("## FINAL INVESTMENT VERDICT")
    print("##########################################\n")
    print(result)
