from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import uvicorn
import os
import tempfile
import shutil
from pathlib import Path
import logging

from services.git_service import GitService
from services.file_analyzer import FileAnalyzer
from services.metrics_calculator import MetricsCalculator
from models.analysis_request import AnalysisRequest
from models.analysis_response import AnalysisResponse, Metrics, AnalysisResult

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="DevOps Agent",
    description="A DevOps agent that analyzes Git repositories for infrastructure and performance metrics",
    version="1.0.0"
)

# Initialize services
git_service = GitService()
file_analyzer = FileAnalyzer()
metrics_calculator = MetricsCalculator()

@app.get("/")
async def root():
    return {"message": "DevOps Agent API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_repository(request: AnalysisRequest):
    """
    Analyze a Git repository for DevOps metrics and return a score.
    
    This endpoint clones the specified repository, analyzes infrastructure configurations,
    and returns a comprehensive DevOps score based on various metrics including:
    - Autoscaling configuration
    - CPU optimization
    - Memory optimization
    - Resource efficiency
    - Security practices
    - Monitoring setup
    """
    temp_dir = None
    try:
        # Validate request
        if not request.repo_url:
            raise HTTPException(status_code=400, detail="Repository URL is required")
        
        # Clone the repository
        temp_dir = git_service.clone_repository(
            repo_url=request.repo_url,
            branch=request.branch,
            target_path=request.target_path
        )
        
        # Analyze files for infrastructure configurations
        analysis_results = file_analyzer.analyze_directory(temp_dir)
        
        if not analysis_results:
            return AnalysisResponse(
                repo_url=request.repo_url,
                branch=request.branch,
                score=0.0,
                metrics=Metrics(
                    autoscaling_score=0.0,
                    cpu_optimization_score=0.0,
                    memory_optimization_score=0.0,
                    resource_efficiency_score=0.0,
                    security_score=0.0,
                    monitoring_score=0.0,
                    overall_score=0.0
                ),
                analysis_results=[],
                status="success",
                message="No infrastructure configuration files found"
            )
        
        # Calculate metrics and score
        metrics_dict = metrics_calculator.calculate_metrics(analysis_results)
        metrics = Metrics(**metrics_dict)
        
        return AnalysisResponse(
            repo_url=request.repo_url,
            branch=request.branch,
            score=metrics.overall_score,
            metrics=metrics,
            analysis_results=[AnalysisResult(**result) for result in analysis_results],
            status="success"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing repository: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze repository: {str(e)}")
    finally:
        # Clean up temporary directory
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)

@app.get("/metrics/weights")
async def get_metric_weights():
    """
    Get the current weights used for calculating the overall DevOps score.
    """
    return {
        "metric_weights": metrics_calculator.metric_weights,
        "description": "These weights determine how much each metric contributes to the overall score"
    }

@app.get("/supported-files")
async def get_supported_files():
    """
    Get information about supported file types and patterns.
    """
    return {
        "supported_extensions": file_analyzer.supported_extensions,
        "supported_patterns": list(file_analyzer.patterns.keys()),
        "description": "File types and patterns that the analyzer can process"
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
