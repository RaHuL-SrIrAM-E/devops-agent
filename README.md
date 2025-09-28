# DevOps Agent

A FastAPI-based DevOps agent that analyzes Git repositories for infrastructure and performance metrics. The agent clones repositories, scans for configuration files, and provides comprehensive scoring based on various DevOps best practices.

## Features

- **Git Repository Analysis**: Clone and analyze any Git repository from any branch
- **Multi-Format Support**: Analyzes Kubernetes YAML, Dockerfiles, Terraform files, and more
- **Comprehensive Scoring**: Evaluates autoscaling, CPU optimization, memory usage, resource efficiency, security, and monitoring
- **RESTful API**: Easy-to-use FastAPI endpoints with automatic documentation
- **Docker Support**: Containerized deployment with Docker and Docker Compose

## Supported File Types

- **Kubernetes**: `.yaml`, `.yml` files with deployments, services, HPA, VPA
- **Docker**: `Dockerfile`, `docker-compose.yml`
- **Terraform**: `.tf`, `.tfvars` files
- **Configuration**: `.env`, `.properties`, `.conf` files
- **Package Management**: `package.json`

## Metrics Evaluated

### 1. Autoscaling Score (25% weight)
- Horizontal Pod Autoscaler (HPA) configuration
- Vertical Pod Autoscaler (VPA) setup
- Min/max replica configurations
- Autoscaling metrics and thresholds

### 2. CPU Optimization Score (20% weight)
- CPU limits and requests
- Resource allocation efficiency
- CPU utilization patterns

### 3. Memory Optimization Score (20% weight)
- Memory limits and requests
- Memory allocation efficiency
- Memory utilization patterns

### 4. Resource Efficiency Score (15% weight)
- Replica count optimization
- Resource limits vs requests balance
- Overall resource utilization

### 5. Security Score (10% weight)
- Base image security (official images)
- Service type security (ClusterIP vs NodePort)
- Security best practices

### 6. Monitoring Score (10% weight)
- Monitoring endpoint exposure
- Metrics collection setup
- Observability configurations

## Quick Start

### Using Docker Compose (Recommended)

1. Clone the repository:
```bash
git clone <your-repo-url>
cd devops-agent
```

2. Start the service:
```bash
docker-compose up -d
```

3. Access the API:
- API: http://localhost:8000
- Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### Using Python directly

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python main.py
```

## API Usage

### Analyze a Repository

```bash
curl -X POST "http://localhost:8000/analyze" \
     -H "Content-Type: application/json" \
     -d '{
       "repo_url": "https://github.com/kubernetes/kubernetes",
       "branch": "main"
     }'
```

### Example Response

```json
{
  "repo_url": "https://github.com/kubernetes/kubernetes",
  "branch": "main",
  "score": 85.5,
  "metrics": {
    "autoscaling_score": 90.0,
    "cpu_optimization_score": 80.0,
    "memory_optimization_score": 85.0,
    "resource_efficiency_score": 75.0,
    "security_score": 90.0,
    "monitoring_score": 85.0,
    "overall_score": 85.5
  },
  "analysis_results": [
    {
      "file_path": "/tmp/repo/deployment.yaml",
      "file_type": "kubernetes",
      "findings": [
        {
          "type": "hpa_min_replicas",
          "value": 2,
          "severity": "info",
          "message": "HPA minimum replicas: 2"
        }
      ],
      "score": 85.0
    }
  ],
  "status": "success"
}
```

### Get Metric Weights

```bash
curl "http://localhost:8000/metrics/weights"
```

### Get Supported Files

```bash
curl "http://localhost:8000/supported-files"
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Root endpoint with basic info |
| `/health` | GET | Health check endpoint |
| `/analyze` | POST | Analyze a Git repository |
| `/metrics/weights` | GET | Get current metric weights |
| `/supported-files` | GET | Get supported file types |

## Configuration

The application can be configured through environment variables or by modifying `config.py`:

- `API_HOST`: API host (default: 0.0.0.0)
- `API_PORT`: API port (default: 8000)
- `LOG_LEVEL`: Logging level (default: INFO)
- `GIT_CLONE_TIMEOUT`: Git clone timeout in seconds (default: 300)

## Development

### Project Structure

```
devops-agent/
├── main.py                 # FastAPI application
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── Dockerfile             # Docker configuration
├── docker-compose.yml     # Docker Compose configuration
├── models/                # Pydantic models
│   ├── analysis_request.py
│   └── analysis_response.py
└── services/              # Business logic
    ├── git_service.py     # Git operations
    ├── file_analyzer.py   # File analysis
    └── metrics_calculator.py # Scoring logic
```

### Adding New File Types

1. Add the file extension to `SUPPORTED_EXTENSIONS` in `config.py`
2. Add analysis patterns to `FileAnalyzer.patterns`
3. Implement analysis logic in `FileAnalyzer._analyze_content()`
4. Update scoring logic in `MetricsCalculator` if needed

### Adding New Metrics

1. Add the metric to `METRIC_WEIGHTS` in `config.py`
2. Implement calculation logic in `MetricsCalculator`
3. Update the `Metrics` model in `models/analysis_response.py`

## Testing

Test the API with sample repositories:

```bash
# Test with a Kubernetes repository
curl -X POST "http://localhost:8000/analyze" \
     -H "Content-Type: application/json" \
     -d '{"repo_url": "https://github.com/kubernetes/examples", "branch": "master"}'

# Test with a Docker repository
curl -X POST "http://localhost:8000/analyze" \
     -H "Content-Type: application/json" \
     -d '{"repo_url": "https://github.com/docker/awesome-compose", "branch": "main"}'
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Troubleshooting

### Common Issues

1. **Git clone fails**: Ensure the repository URL is accessible and the branch exists
2. **No files analyzed**: Check if the repository contains supported file types
3. **Low scores**: Review the analysis results to understand what configurations are missing

### Logs

Check the application logs for detailed information:

```bash
# Docker Compose logs
docker-compose logs -f devops-agent

# Direct Python logs
python main.py
```

## Roadmap

- [ ] Support for Helm charts
- [ ] Integration with CI/CD pipelines
- [ ] Historical analysis tracking
- [ ] Custom scoring rules
- [ ] Webhook support for automated analysis
- [ ] Multi-repository batch analysis
