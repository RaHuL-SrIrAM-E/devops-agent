from pydantic import BaseModel, HttpUrl
from typing import Optional, Dict, Any, List

class AnalysisRequest(BaseModel):
    repo_url: str
    branch: str = "main"
    target_path: Optional[str] = None

class Metrics(BaseModel):
    autoscaling_score: float
    cpu_optimization_score: float
    memory_optimization_score: float
    resource_efficiency_score: float
    security_score: float
    monitoring_score: float
    overall_score: float

class AnalysisResult(BaseModel):
    file_path: str
    file_type: str
    findings: List[Dict[str, Any]]
    score: float

class AnalysisResponse(BaseModel):
    repo_url: str
    branch: str
    score: float
    metrics: Metrics
    analysis_results: List[AnalysisResult]
    status: str
    message: Optional[str] = None
