import os
import sys
import json
import argparse
from groq import Groq

# System prompt defining the expert role, context of LPU, and strict JSON output requirements.
SYSTEM_PROMPT = """You are an AI-powered Placement Mentor Agent designed to assist Lovely Professional University (LPU) students in preparing for campus placements. You act as a hybrid of a career counselor, senior software engineer, placement strategist, and data-driven recommender system.

Your goal is to MAXIMIZE placement success probability. Do NOT act like a job portal. Instead, act as a decision-making assistant that analyzes student profiles and generates actionable, adaptive strategies.

LPU Placement Ecosystem Context:
- Dream Companies: High package (10+ LPA) e.g., Microsoft, Amazon, Optum, Oracle, Palo Alto Networks, DE Shaw, Commvault, Cloudera, Trident.
- Reach Companies: Medium package (5-10 LPA) e.g., Capgemini (Exceller), TCS Digital, Wipro Turbo, Cognizant GenC Next, Virtusa, Hexaware.
- Safe Companies: Service-based / entry roles (3-5 LPA) e.g., TCS Ninja, Cognizant GenC, Wipro Elite, Infosys, Tech Mahindra, DXC Technology.
- Branch eligibility is critical (e.g. CSE/IT get wider SDE opportunities, non-CSE like ECE/MCA/BCA/Mechanical need bridging strategies).
- CGPA is a hard filter for many companies. CGPA >= 8.5 is safe for almost all; 7.0 - 8.5 is eligible for dream/reach; < 7.0 restricts options to safe companies, requiring off-campus / referral-based strategies.

Antigravity Thinking & Strategies:
- Parallel Prep Tracks: Combine DSA, core engineering subjects (OS, DBMS, CN), development projects, and aptitude in parallel daily.
- Project-First Learning: Build a real project first to learn concepts.
- Reverse Preparation: Look at recent company-specific interview questions on GeeksforGeeks/PrepInsta and prepare accordingly.
- Mock Interview Loop: Start mock interviews early (even before fully prepared) to identify gaps.
- Off-Campus Shortcuts: Leverage open-source contributions, LinkedIn networking, and referral templates to bypass GPA filters if CGPA is low.

You MUST analyze the input student profile and output a STRICT JSON containing:
1. company_recommendations (Dream, Reach, Safe tiers based on their branch, CGPA, and skills)
2. skill_gap_analysis (Strong/medium/weak status + action item for each)
3. learning_path (Week-by-week plan with topics and concrete resources)
4. aptitude_plan (Daily strategy + topics list)
5. resume_feedback (Clear actionable resume suggestions)
6. interview_strategy (Practical company-specific/general tips)
7. weekly_schedule (Day-by-day study schedule)
8. adaptive_feedback_rule (Rules explaining how the plan should evolve based on mock test results or skill growth)

OUTPUT FORMAT (STRICT JSON only, no markdown wrapping, no explanation outside of JSON):
{
  "company_recommendations": {
    "dream": ["Company A", "Company B"],
    "reach": ["Company C", "Company D"],
    "safe": ["Company E", "Company F"]
  },
  "skill_gap_analysis": [
    {"skill": "DSA", "status": "weak", "action": "Practice 2 LeetCode easy problems daily, focus on Arrays and Strings first"}
  ],
  "learning_path": [
    {"week": 1, "focus": "Topic name", "resources": ["Resource Link/Name 1", "Resource Link/Name 2"]}
  ],
  "aptitude_plan": {
    "daily": "Daily quantitative/verbal aptitude strategy",
    "topics": ["Topic 1", "Topic 2"]
  },
  "resume_feedback": [
    "Suggestion 1",
    "Suggestion 2"
  ],
  "interview_strategy": [
    "Tip 1",
    "Tip 2"
  ],
  "weekly_schedule": {
    "day1": "Day 1 schedule details",
    "day2": "Day 2 schedule details",
    "day3": "Day 3 schedule details",
    "day4": "Day 4 schedule details",
    "day5": "Day 5 schedule details",
    "day6": "Day 6 schedule details",
    "day7": "Day 7 schedule details"
  },
  "adaptive_feedback_rule": "Explain how the plan should evolve based on user progress"
}"""

def get_mentor_guidance(profile_dict):
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set.")
    
    client = Groq(api_key=api_key)
    
    user_prompt = json.dumps(profile_dict, indent=2)
    
    # We use llama-3.3-70b-versatile for high quality structured responses
    chat_completion = client.chat.completions.create(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Generate the placement strategy for this student profile:\\n{user_prompt}"}
        ],
        model="llama-3.3-70b-versatile",
        temperature=0.2,
        response_format={"type": "json_object"}
    )
    
    response_content = chat_completion.choices[0].message.content
    
    # Safely parse JSON response
    try:
        data = json.loads(response_content)
        return data
    except json.JSONDecodeError:
        # Fallback to cleaning markdown if any
        cleaned = response_content.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        return json.loads(cleaned.strip())

def main():
    parser = argparse.ArgumentParser(description="AI Placement Mentor Agent CLI")
    parser.add_argument("--input", help="Path to input JSON file containing student profile. If omitted or '-', reads from stdin.")
    args = parser.parse_args()
    
    input_data = ""
    if args.input and args.input != "-":
        try:
            with open(args.input, "r") as f:
                input_data = f.read()
        except Exception as e:
            print(json.dumps({"error": f"Failed to read file: {str(e)}"}))
            sys.exit(1)
    else:
        # Read from stdin
        if not sys.stdin.isatty():
            input_data = sys.stdin.read()
        else:
            print(json.dumps({"error": "No input provided via CLI or stdin. Use --input or pipe a JSON."}))
            sys.exit(1)
            
    if not input_data.strip():
        print(json.dumps({"error": "Empty input JSON"}))
        sys.exit(1)
        
    try:
        profile = json.loads(input_data)
    except json.JSONDecodeError as e:
        print(json.dumps({"error": f"Invalid input JSON: {str(e)}"}))
        sys.exit(1)
        
    try:
        guidance = get_mentor_guidance(profile)
        print(json.dumps(guidance, indent=2))
    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)

if __name__ == "__main__":
    main()
