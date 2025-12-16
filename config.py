import os
from dotenv import load_dotenv

load_dotenv()

LLM_ROUTER_URL = os.getenv("LLM_ROUTER_URL", "https://llmrouter-production.up.railway.app/api/query")
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "claude")

# Multi-judge configuration
# In the future, this can be a list of different models e.g. ["claude", "gpt-4", "llama3"]
JUDGE_PROVIDERS = [LLM_PROVIDER] * 3 
PASSING_SCORE_THRESHOLD = 7.0
