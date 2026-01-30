# GitHub Issue Analyzer (FastAPI + SQLite + Gemini)

A service to fetch, cache, and analyze GitHub issues using natural language prompts.

## Features

- **FastAPI Backend**: Asynchronous endpoints for scanning and analysis.
- **SQLite Caching**: Durable local storage using SQLAlchemy.
- **Gemini 2.5 Flash**: High-speed, long-context LLM analysis.
- **Durable Storage**: Chosen SQLite over in-memory because GitHub issue data can be large, and we want to preserve the cache across server restarts for cost/rate-limiting efficiency.

## Quick Start

1. **Install Dependencies**:

   ```bash
   pip install -r requirements.txt
   ```
2. **Setup Environment**:
   The `.env` file is already pre-configured with the API Key for the demo and the name of the model (gemini-2.5-flash).
3. **Run the Server**:

   ```bash
   python main.py
   ```

   The API will be available at `http://localhost:8000`.

## API Documentation

- `POST /scan`: Fetch and cache issues for a repo.
  ```json
  { "repo": "owner/repo" }
  ```
- `POST /analyze`: Ask questions about the cached issues.
  ```json
  { "repo": "owner/repo", "prompt": "Summarize the top 3 critical bugs." }
  ```

## Design Choices

- **SQLite**: I chose SQLite because it strikes the perfect balance between simplicity and durability. Unlike in-memory storage, it persists data across restarts, and unlike raw JSON, it allows for structured querying if we want to expand the feature set (e.g., searching by date).
- **Gemini 2.5 Flash**: Selected for its massive context window (1M+ tokens), which allows us to feed hundreds of GitHub issues into a single prompt without complex chunking logic.

## AI Prompts Used

- **Project Setup**: "Set up a FastAPI project with SQLAlchemy and SQLite to store GitHub issue metadata."
- **GitHub Client**: "Write an async Python function to fetch all open issues from a GitHub repo using httpx, handling pagination and filtering out PRs."
- **LLM Integration**: "Create a logic to send a user prompt and a list of GitHub issues to Gemini (google-generativeai), with a clear system instruction for analysis."
- **Final LLM Request Template**:
  ```text
  You are a GitHub issue analyzer. You will be provided with a list of open issues from a repository 
  and a user prompt. Your task is to analyze these issues based on the user's request. 
  Be concise, insightful, and provide actionable recommendations.

  User Request: {user_prompt}

  Issues Data:
  {issues_text}
  ```
