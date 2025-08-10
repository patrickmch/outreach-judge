import json
import requests
from config import LLM_ROUTER_URL, LLM_PROVIDER

def construct_prompt(profile_data, criteria_list):
    criteria_text = "\n".join([f"- {c['name']}: {c['description']}" for c in criteria_list])
    
    prompt = f"""
You are an expert LinkedIn Analyst. Your task is to evaluate a prospect based on their profile and post history against a specific set of criteria.

CRITERIA:
{criteria_text}

PROSPECT PROFILE:
Name: {profile_data.get('name', 'Unknown')}
Title: {profile_data.get('title', 'Unknown')}
Summary: {profile_data.get('summary', '')}

POST HISTORY:
{json.dumps(profile_data.get('posts', []), indent=2)}

INSTRUCTIONS:
1. Analyze the prospect's profile and posts carefully.
2. For each criterion, provide a brief assessment.
3. Calculate a final score out of 10 based on how well they meet the criteria (10 being a perfect fit).
4. Provide a JSON response in the following format:
{{
  "assessments": [
    {{ "criterion": "Name", "assessment": "..." }}
  ],
  "final_score": 8.5,
  "reasoning": "..."
}}
"""
    return prompt

def analyze_prospect(profile_data, criteria_data):
    prompt = construct_prompt(profile_data, criteria_data['criteria'])
    
    payload = {
        "prompt": prompt,
        "llm": LLM_PROVIDER
    }
    
    try:
        response = requests.post(LLM_ROUTER_URL, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling LLM Router: {e}")
        return None
