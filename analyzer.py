import json
import requests
from config import LLM_ROUTER_URL, LLM_PROVIDER

import json
import requests
import re
from config import LLM_ROUTER_URL, JUDGE_PROVIDERS, PASSING_SCORE_THRESHOLD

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
Ensure the response is valid JSON.
"""
    return prompt

def extract_json_from_text(text):
    """
    Extracts JSON object from a string, handling Markdown code blocks.
    """
    try:
        # Try direct parsing first
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Look for code blocks
    match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
            
    # Look for the first '{' and last '}'
    match = re.search(r'(\{.*\})', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
            
    return None

def _analyze_single(profile_data, criteria_data, provider):
    prompt = construct_prompt(profile_data, criteria_data['criteria'])
    
    payload = {
        "prompt": prompt,
        "llm": provider
    }
    
    try:
        response = requests.post(LLM_ROUTER_URL, json=payload)
        response.raise_for_status()
        result = response.json()
        
        # specific handling for the router's response structure
        # assuming result is {'response': '...LLM output...'} or similar
        content = result.get('response', result)
        
        if isinstance(content, str):
            parsed_content = extract_json_from_text(content)
            if parsed_content:
                return parsed_content
            else:
                print(f"Warning: Could not parse JSON from provider {provider}")
                return {"error": "Failed to parse JSON", "raw_output": content}
        return content
        
    except requests.exceptions.RequestException as e:
        print(f"Error calling LLM Router ({provider}): {e}")
        return None

def analyze_prospect(profile_data, criteria_data):
    results = []
    print(f"Starting analysis with {len(JUDGE_PROVIDERS)} judges...")
    
    for i, provider in enumerate(JUDGE_PROVIDERS):
        print(f"Judge {i+1} ({provider}) is thinking...")
        result = _analyze_single(profile_data, criteria_data, provider)
        if result and "final_score" in result:
            results.append(result)
        else:
            print(f"Judge {i+1} failed to provide a valid score.")

    if not results:
        return {"error": "No valid analysis results obtained."}

    # Aggregate scores
    total_score = sum(r['final_score'] for r in results)
    average_score = total_score / len(results)
    
    decision = "REACH OUT" if average_score >= PASSING_SCORE_THRESHOLD else "SKIP"
    
    final_output = {
        "decision": decision,
        "average_score": round(average_score, 2),
        "judge_count": len(results),
        "individual_assessments": results
    }
    
    return final_output
