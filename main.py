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
    
    if result and "decision" in result:
        print("\n=== Analysis Result ===")
        print(f"Decision: {result['decision']}")
        print(f"Average Score: {result['average_score']} / 10")
        print(f"Judges Consulted: {result['judge_count']}")
        print("\n--- Individual Assessments ---")
        for i, assessment in enumerate(result['individual_assessments']):
            print(f"\nJudge {i+1} Score: {assessment.get('final_score', 'N/A')}")
            print(f"Reasoning: {assessment.get('reasoning', 'N/A')}")
    elif result:
        print("\nAnalysis Result (Raw):")
        print(result)
    else:
        print("Analysis failed.")

if __name__ == "__main__":
    main()

