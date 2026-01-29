from sqlalchemy import Column, Integer, String, DateTime, Text
from database import Base
import datetime

class GitHubIssue(Base):
    __tablename__ = "issues"

    id = Column(Integer, primary_key=True, index=True)
    github_id = Column(Integer)
    repo = Column(String, index=True)
    title = Column(String)
    body = Column(Text)
    html_url = Column(String)
    created_at = Column(DateTime)
    fetched_at = Column(DateTime, default=datetime.datetime.utcnow)
