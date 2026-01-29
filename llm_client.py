import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

async def analyze_issues_with_llm(issues: list, user_prompt: str) -> str:
    """
    Combine user prompt and cached issues into an LLM request.
    """
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    model = genai.GenerativeModel(model_name)
    
    # Format issues for the prompt
    issues_text = ""
    for idx, issue in enumerate(issues):
        issues_text += f"\n--- Issue {idx+1} ---\n"
        issues_text += f"Title: {issue.title}\n"
        issues_text += f"URL: {issue.html_url}\n"
        issues_text += f"Created At: {issue.created_at}\n"
        issues_text += f"Body: {issue.body[:500]}...\n" # Truncate body to save tokens if needed, though Gemini has a large window
        
    system_instruction = (
        "You are a GitHub issue analyzer. You will be provided with a list of open issues from a repository "
        "and a user prompt. Your task is to analyze these issues based on the user's request. "
        "Be concise, insightful, and provide actionable recommendations."
    )
    
    full_prompt = f"{system_instruction}\n\nUser Request: {user_prompt}\n\nIssues Data:\n{issues_text}"
    
    try:
        # Using sync and in-thread since SDK is primarily sync but we want to avoid blocking
        # However, for simplicity in a small service, we'll call it directly.
        # In a production app, we'd use a thread pool.
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        return f"Error during LLM analysis: {str(e)}"
