import os
import yaml
import json
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class FileAnalyzer:
    def __init__(self):
        self.supported_extensions = {
            '.yaml', '.yml', '.json', '.tf', '.tfvars', 
            '.dockerfile', '.env', '.properties', '.conf'
        }
        
        # Patterns to look for in different file types
        self.patterns = {
            'kubernetes': {
                'deployment': r'kind:\s*Deployment',
                'service': r'kind:\s*Service',
                'hpa': r'kind:\s*HorizontalPodAutoscaler',
                'vpa': r'kind:\s*VerticalPodAutoscaler',
                'resource_limits': r'resources:\s*\n\s*limits:',
                'resource_requests': r'resources:\s*\n\s*requests:',
                'cpu_limit': r'cpu:\s*["\']?(\d+[m]?)["\']?',
                'memory_limit': r'memory:\s*["\']?(\d+[Mi|Gi|M|G]?)["\']?',
                'replicas': r'replicas:\s*(\d+)',
                'autoscaling': r'autoscaling:\s*\n\s*enabled:\s*true'
            },
            'docker': {
                'from': r'FROM\s+(\S+)',
                'expose': r'EXPOSE\s+(\d+)',
                'run': r'RUN\s+(.+)',
                'copy': r'COPY\s+(.+)',
                'workdir': r'WORKDIR\s+(.+)'
            },
            'terraform': {
                'resource': r'resource\s+"(\w+)"\s+"(\w+)"',
                'instance_type': r'instance_type\s*=\s*"([^"]+)"',
                'cpu_cores': r'cpu_cores\s*=\s*(\d+)',
                'memory': r'memory\s*=\s*(\d+)',
                'autoscaling': r'autoscaling\s*=\s*true',
                'min_size': r'min_size\s*=\s*(\d+)',
                'max_size': r'max_size\s*=\s*(\d+)'
            }
        }
    
    def analyze_directory(self, directory_path: str) -> List[Dict[str, Any]]:
        """
        Analyze all relevant files in a directory for DevOps configurations.
        
        Args:
            directory_path: Path to the directory to analyze
            
        Returns:
            List of analysis results for each file
        """
        results = []
        
        try:
            for root, dirs, files in os.walk(directory_path):
                # Skip hidden directories and common non-relevant directories
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['node_modules', '__pycache__', 'venv']]
                
                for file in files:
                    file_path = os.path.join(root, file)
                    file_ext = Path(file).suffix.lower()
                    
                    # Check if file extension is supported
                    if file_ext in self.supported_extensions or file.lower() in ['dockerfile', 'docker-compose.yml']:
                        analysis_result = self.analyze_file(file_path)
                        if analysis_result:
                            results.append(analysis_result)
            
            logger.info(f"Analyzed {len(results)} files")
            return results
            
        except Exception as e:
            logger.error(f"Error analyzing directory {directory_path}: {e}")
            return []
    
    def analyze_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        Analyze a single file for DevOps configurations.
        
        Args:
            file_path: Path to the file to analyze
            
        Returns:
            Analysis result dictionary or None if file couldn't be analyzed
        """
        try:
            file_name = os.path.basename(file_path)
            file_ext = Path(file_path).suffix.lower()
            
            # Determine file type
            file_type = self._determine_file_type(file_name, file_ext)
            
            # Read file content
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Analyze based on file type
            findings = self._analyze_content(content, file_type)
            
            if findings:
                return {
                    "file_path": file_path,
                    "file_type": file_type,
                    "findings": findings,
                    "score": self._calculate_file_score(findings, file_type)
                }
            
            return None
            
        except Exception as e:
            logger.warning(f"Could not analyze file {file_path}: {e}")
            return None
    
    def _determine_file_type(self, file_name: str, file_ext: str) -> str:
        """Determine the type of configuration file."""
        file_name_lower = file_name.lower()
        
        if file_name_lower in ['dockerfile', 'docker-compose.yml', 'docker-compose.yaml']:
            return 'docker'
        elif file_ext in ['.tf', '.tfvars']:
            return 'terraform'
        elif file_ext in ['.yaml', '.yml'] and any(keyword in file_name_lower for keyword in ['k8s', 'kubernetes', 'deployment', 'service']):
            return 'kubernetes'
        elif file_ext in ['.json'] and 'package' in file_name_lower:
            return 'package'
        elif file_ext in ['.env', '.properties', '.conf']:
            return 'config'
        else:
            return 'generic'
    
    def _analyze_content(self, content: str, file_type: str) -> List[Dict[str, Any]]:
        """Analyze file content based on its type."""
        findings = []
        
        if file_type == 'kubernetes':
            findings.extend(self._analyze_kubernetes(content))
        elif file_type == 'docker':
            findings.extend(self._analyze_docker(content))
        elif file_type == 'terraform':
            findings.extend(self._analyze_terraform(content))
        elif file_type == 'package':
            findings.extend(self._analyze_package_json(content))
        elif file_type == 'config':
            findings.extend(self._analyze_config_file(content))
        
        return findings
    
    def _analyze_kubernetes(self, content: str) -> List[Dict[str, Any]]:
        """Analyze Kubernetes YAML content."""
        findings = []
        
        try:
            # Parse YAML
            docs = list(yaml.safe_load_all(content))
            
            for doc in docs:
                if not doc or not isinstance(doc, dict):
                    continue
                
                kind = doc.get('kind', '').lower()
                
                if kind == 'deployment':
                    findings.extend(self._analyze_deployment(doc))
                elif kind == 'horizontalpodautoscaler':
                    findings.extend(self._analyze_hpa(doc))
                elif kind == 'service':
                    findings.extend(self._analyze_service(doc))
                    
        except yaml.YAMLError as e:
            logger.warning(f"YAML parsing error: {e}")
        
        return findings
    
    def _analyze_deployment(self, doc: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze Kubernetes Deployment."""
        findings = []
        
        spec = doc.get('spec', {})
        replicas = spec.get('replicas', 1)
        
        findings.append({
            "type": "replicas",
            "value": replicas,
            "severity": "info",
            "message": f"Deployment has {replicas} replicas"
        })
        
        # Analyze containers
        containers = spec.get('template', {}).get('spec', {}).get('containers', [])
        for container in containers:
            resources = container.get('resources', {})
            
            # CPU and Memory limits/requests
            limits = resources.get('limits', {})
            requests = resources.get('requests', {})
            
            if limits:
                cpu_limit = limits.get('cpu')
                memory_limit = limits.get('memory')
                
                if cpu_limit:
                    findings.append({
                        "type": "cpu_limit",
                        "value": cpu_limit,
                        "severity": "info",
                        "message": f"CPU limit set to {cpu_limit}"
                    })
                
                if memory_limit:
                    findings.append({
                        "type": "memory_limit",
                        "value": memory_limit,
                        "severity": "info",
                        "message": f"Memory limit set to {memory_limit}"
                    })
            
            if requests:
                cpu_request = requests.get('cpu')
                memory_request = requests.get('memory')
                
                if cpu_request:
                    findings.append({
                        "type": "cpu_request",
                        "value": cpu_request,
                        "severity": "info",
                        "message": f"CPU request set to {cpu_request}"
                    })
                
                if memory_request:
                    findings.append({
                        "type": "memory_request",
                        "value": memory_request,
                        "severity": "info",
                        "message": f"Memory request set to {memory_request}"
                    })
        
        return findings
    
    def _analyze_hpa(self, doc: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze HorizontalPodAutoscaler."""
        findings = []
        
        spec = doc.get('spec', {})
        min_replicas = spec.get('minReplicas', 1)
        max_replicas = spec.get('maxReplicas', 10)
        
        findings.append({
            "type": "hpa_min_replicas",
            "value": min_replicas,
            "severity": "info",
            "message": f"HPA minimum replicas: {min_replicas}"
        })
        
        findings.append({
            "type": "hpa_max_replicas",
            "value": max_replicas,
            "severity": "info",
            "message": f"HPA maximum replicas: {max_replicas}"
        })
        
        # Check metrics
        metrics = spec.get('metrics', [])
        for metric in metrics:
            if metric.get('type') == 'Resource':
                resource_name = metric.get('resource', {}).get('name')
                target_value = metric.get('resource', {}).get('target', {}).get('averageUtilization')
                
                if resource_name and target_value:
                    findings.append({
                        "type": "hpa_metric",
                        "value": f"{resource_name}: {target_value}%",
                        "severity": "info",
                        "message": f"HPA targets {resource_name} at {target_value}% utilization"
                    })
        
        return findings
    
    def _analyze_service(self, doc: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze Kubernetes Service."""
        findings = []
        
        spec = doc.get('spec', {})
        service_type = spec.get('type', 'ClusterIP')
        
        findings.append({
            "type": "service_type",
            "value": service_type,
            "severity": "info",
            "message": f"Service type: {service_type}"
        })
        
        return findings
    
    def _analyze_docker(self, content: str) -> List[Dict[str, Any]]:
        """Analyze Dockerfile content."""
        findings = []
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            
            if line.startswith('FROM'):
                base_image = line.split()[1] if len(line.split()) > 1 else 'unknown'
                findings.append({
                    "type": "base_image",
                    "value": base_image,
                    "severity": "info",
                    "message": f"Base image: {base_image}"
                })
            
            elif line.startswith('EXPOSE'):
                port = line.split()[1] if len(line.split()) > 1 else 'unknown'
                findings.append({
                    "type": "exposed_port",
                    "value": port,
                    "severity": "info",
                    "message": f"Exposed port: {port}"
                })
        
        return findings
    
    def _analyze_terraform(self, content: str) -> List[Dict[str, Any]]:
        """Analyze Terraform content."""
        findings = []
        
        # Look for instance types
        instance_types = re.findall(r'instance_type\s*=\s*"([^"]+)"', content)
        for instance_type in instance_types:
            findings.append({
                "type": "instance_type",
                "value": instance_type,
                "severity": "info",
                "message": f"Instance type: {instance_type}"
            })
        
        # Look for autoscaling groups
        if 'autoscaling' in content.lower():
            findings.append({
                "type": "autoscaling_enabled",
                "value": True,
                "severity": "info",
                "message": "Autoscaling configuration found"
            })
        
        return findings
    
    def _analyze_package_json(self, content: str) -> List[Dict[str, Any]]:
        """Analyze package.json content."""
        findings = []
        
        try:
            data = json.loads(content)
            
            # Check for scripts that might indicate resource usage
            scripts = data.get('scripts', {})
            for script_name, script_command in scripts.items():
                if any(keyword in script_command.lower() for keyword in ['build', 'start', 'dev']):
                    findings.append({
                        "type": "npm_script",
                        "value": f"{script_name}: {script_command}",
                        "severity": "info",
                        "message": f"NPM script: {script_name}"
                    })
            
        except json.JSONDecodeError:
            pass
        
        return findings
    
    def _analyze_config_file(self, content: str) -> List[Dict[str, Any]]:
        """Analyze configuration files."""
        findings = []
        
        # Look for common configuration patterns
        lines = content.split('\n')
        for line in lines:
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                
                if any(keyword in key.lower() for keyword in ['memory', 'cpu', 'port', 'thread']):
                    findings.append({
                        "type": "config_setting",
                        "value": f"{key}={value}",
                        "severity": "info",
                        "message": f"Configuration: {key}={value}"
                    })
        
        return findings
    
    def _calculate_file_score(self, findings: List[Dict[str, Any]], file_type: str) -> float:
        """Calculate a score for the file based on findings."""
        if not findings:
            return 0.0
        
        score = 0.0
        total_weight = 0.0
        
        for finding in findings:
            weight = self._get_finding_weight(finding['type'], file_type)
            severity_multiplier = self._get_severity_multiplier(finding.get('severity', 'info'))
            
            score += weight * severity_multiplier
            total_weight += weight
        
        return (score / total_weight) * 100 if total_weight > 0 else 0.0
    
    def _get_finding_weight(self, finding_type: str, file_type: str) -> float:
        """Get weight for a specific finding type."""
        weights = {
            'kubernetes': {
                'hpa_min_replicas': 2.0,
                'hpa_max_replicas': 2.0,
                'hpa_metric': 3.0,
                'cpu_limit': 1.5,
                'memory_limit': 1.5,
                'cpu_request': 1.0,
                'memory_request': 1.0,
                'replicas': 1.0,
                'service_type': 0.5
            },
            'docker': {
                'base_image': 1.0,
                'exposed_port': 0.5
            },
            'terraform': {
                'instance_type': 1.5,
                'autoscaling_enabled': 2.0
            },
            'package': {
                'npm_script': 0.5
            },
            'config': {
                'config_setting': 0.5
            }
        }
        
        return weights.get(file_type, {}).get(finding_type, 0.5)
    
    def _get_severity_multiplier(self, severity: str) -> float:
        """Get multiplier based on severity."""
        multipliers = {
            'critical': 3.0,
            'high': 2.0,
            'medium': 1.5,
            'low': 1.0,
            'info': 0.8
        }
        return multipliers.get(severity, 1.0)
