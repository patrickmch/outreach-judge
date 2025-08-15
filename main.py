import json
import argparse
from analyzer import analyze_prospect

def load_json(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)

def main():
    parser = argparse.ArgumentParser(description="Analyze LinkedIn Prospect")
    parser.add_argument("--profile", default="profile.json", help="Path to profile JSON file")
    parser.add_argument("--criteria", default="criteria.json", help="Path to criteria JSON file")
    args = parser.parse_args()

    print(f"Loading profile from {args.profile}...")
    profile = load_json(args.profile)
    
    print(f"Loading criteria from {args.criteria}...")
    criteria = load_json(args.criteria)

    print("Analyzing prospect...")
    result = analyze_prospect(profile, criteria)
    
    if result:
        print("\nAnalysis Result:")
        # The router returns a JSON object, but the 'response' field inside might be a string (the LLM output)
        # depending on how llm_router is structured. 
        # Based on investigation, QueryResponse has 'response' field.
        print(result.get('response', result))
    else:
        print("Analysis failed.")

if __name__ == "__main__":
    main()

