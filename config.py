import os
from dotenv import load_dotenv

load_dotenv()

LLM_ROUTER_URL = os.getenv("LLM_ROUTER_URL", "https://your-llm-router-url.up.railway.app/api/query")
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "claude")
