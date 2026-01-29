import httpx
from typing import List, Dict
import datetime

async def fetch_github_issues(repo: str) -> List[Dict]:
    """
    Fetch all open issues from a given GitHub repository.
    repo format: "owner/repository-name"
    """
    url = f"https://api.github.com/repos/{repo}/issues"
    params = {
        "state": "open",
        "per_page": 100
    }
    
    issues = []
    async with httpx.AsyncClient(follow_redirects=True) as client:
        headers = {"User-Agent": "GitHub-Issue-Analyzer"}
        while url:
            response = await client.get(url, params=params, headers=headers)
            if response.status_code != 200:
                raise Exception(f"Failed to fetch issues: {response.text}")
            
            batch = response.json()
            # GitHub Issues API also returns Pull Requests, so we filter them out
            # PRs have a 'pull_request' key
            batch_filtered = [
                {
                    "github_id": item["id"],
                    "title": item["title"],
                    "body": item.get("body") or "",
                    "html_url": item["html_url"],
                    "created_at": datetime.datetime.fromisoformat(item["created_at"].replace("Z", "+00:00"))
                }
                for item in batch if "pull_request" not in item
            ]
            issues.extend(batch_filtered)
            
            # Pagination
            if "next" in response.links:
                url = response.links["next"]["url"]
                params = None # URL already contains params
            else:
                url = None
                
    return issues
