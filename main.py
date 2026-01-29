from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import models
import database
import schemas
import github_client
import llm_client
from typing import List

app = FastAPI(title="GitHub Issue Analyzer")

# Enable CORS for the UI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
models.Base.metadata.create_all(bind=database.engine)

@app.post("/scan", response_model=schemas.ScanResponse)
async def scan_repo(request: schemas.ScanRequest, db: Session = Depends(database.get_db)):
    try:
        # Fetch issues from GitHub
        issues_data = await github_client.fetch_github_issues(request.repo)
        
        # Clear old issues for this repo to avoid confusion (or unique constraint)
        db.query(models.GitHubIssue).filter(models.GitHubIssue.repo == request.repo).delete()
        
        # Save to SQLite
        for item in issues_data:
            db_issue = models.GitHubIssue(
                github_id=item["github_id"],
                repo=request.repo,
                title=item["title"],
                body=item["body"],
                html_url=item["html_url"],
                created_at=item["created_at"]
            )
            db.add(db_issue)
        
        db.commit()
        
        return {
            "repo": request.repo,
            "issues_fetched": len(issues_data),
            "cached_successfully": True
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze", response_model=schemas.AnalyzeResponse)
async def analyze_repo(request: schemas.AnalyzeRequest, db: Session = Depends(database.get_db)):
    # Retrieve cached issues
    issues = db.query(models.GitHubIssue).filter(models.GitHubIssue.repo == request.repo).all()
    
    if not issues:
        raise HTTPException(status_code=404, detail="Repo not yet scanned or no open issues cached.")
    
    # Process with LLM
    analysis = await llm_client.analyze_issues_with_llm(issues, request.prompt)
    
    return {"analysis": analysis}

@app.get("/")
async def root():
    return {"message": "GitHub Issue Analyzer API is running. Use /scan and /analyze endpoints."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
