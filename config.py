# DevOps Agent Configuration

# API Configuration
API_HOST = "0.0.0.0"
API_PORT = 8000
API_TITLE = "DevOps Agent"
API_VERSION = "1.0.0"
API_DESCRIPTION = "A DevOps agent that analyzes Git repositories for infrastructure and performance metrics"

# Git Configuration
GIT_CLONE_TIMEOUT = 300  # 5 minutes
GIT_MAX_RETRIES = 3

# File Analysis Configuration
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
SUPPORTED_EXTENSIONS = [
    '.yaml', '.yml', '.json', '.tf', '.tfvars',
    '.dockerfile', '.env', '.properties', '.conf'
]

# Metrics Configuration
METRIC_WEIGHTS = {
    'autoscaling': 0.25,
    'cpu_optimization': 0.20,
    'memory_optimization': 0.20,
    'resource_efficiency': 0.15,
    'security': 0.10,
    'monitoring': 0.10
}

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Temporary Directory Configuration
TEMP_DIR_PREFIX = "devops_agent_"
CLEANUP_TEMP_DIRS = True
