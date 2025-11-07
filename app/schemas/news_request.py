from typing import Optional, Literal
from pydantic import BaseModel
from datetime import datetime

class NewsRequest(BaseModel):
    topic: str = 'malaria'
    fromDate: Optional[datetime] = None
    toDate: Optional[datetime] = None
    storyType: Literal['background', 'context', 'both'] = 'both'
