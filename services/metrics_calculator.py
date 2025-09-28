from typing import List, Dict, Any
import logging
import re

logger = logging.getLogger(__name__)

class MetricsCalculator:
    def __init__(self):
        self.metric_weights = {
            'autoscaling': 0.25,
            'cpu_optimization': 0.20,
            'memory_optimization': 0.20,
            'resource_efficiency': 0.15,
            'security': 0.10,
            'monitoring': 0.10
        }
    
    def calculate_metrics(self, analysis_results: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Calculate various DevOps metrics based on analysis results.
        
        Args:
            analysis_results: List of analysis results from file analyzer
            
        Returns:
            Dictionary containing calculated metrics
        """
        metrics = {
            'autoscaling_score': self._calculate_autoscaling_score(analysis_results),
            'cpu_optimization_score': self._calculate_cpu_optimization_score(analysis_results),
            'memory_optimization_score': self._calculate_memory_optimization_score(analysis_results),
            'resource_efficiency_score': self._calculate_resource_efficiency_score(analysis_results),
            'security_score': self._calculate_security_score(analysis_results),
            'monitoring_score': self._calculate_monitoring_score(analysis_results)
        }
        
        # Calculate overall score
        metrics['overall_score'] = self.calculate_overall_score(metrics)
        
        return metrics
    
    def calculate_overall_score(self, metrics: Dict[str, float]) -> float:
        """
        Calculate overall DevOps score based on individual metrics.
        
        Args:
            metrics: Dictionary of individual metric scores
            
        Returns:
            Overall score (0-100)
        """
        weighted_sum = 0.0
        total_weight = 0.0
        
        for metric_name, weight in self.metric_weights.items():
            metric_key = f"{metric_name}_score"
            if metric_key in metrics:
                weighted_sum += metrics[metric_key] * weight
                total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    def _calculate_autoscaling_score(self, analysis_results: List[Dict[str, Any]]) -> float:
        """Calculate autoscaling configuration score."""
        score = 0.0
        max_score = 100.0
        
        # Check for HPA configurations
        hpa_found = False
        hpa_min_replicas = 0
        hpa_max_replicas = 0
        hpa_metrics_count = 0
        
        for result in analysis_results:
            for finding in result.get('findings', []):
                finding_type = finding.get('type', '')
                
                if finding_type == 'hpa_min_replicas':
                    hpa_found = True
                    hpa_min_replicas = finding.get('value', 0)
                    score += 20  # Base score for having HPA
                
                elif finding_type == 'hpa_max_replicas':
                    hpa_max_replicas = finding.get('value', 0)
                    score += 20  # Base score for having HPA
                
                elif finding_type == 'hpa_metric':
                    hpa_metrics_count += 1
                    score += 15  # Score for each metric
                
                elif finding_type == 'autoscaling_enabled':
                    score += 10  # Score for autoscaling configuration
        
        # Bonus points for good HPA configuration
        if hpa_found:
            if hpa_min_replicas > 0 and hpa_max_replicas > hpa_min_replicas:
                score += 10  # Good min/max ratio
            
            if hpa_metrics_count >= 2:
                score += 10  # Multiple metrics configured
        
        return min(score, max_score)
    
    def _calculate_cpu_optimization_score(self, analysis_results: List[Dict[str, Any]]) -> float:
        """Calculate CPU optimization score."""
        score = 0.0
        max_score = 100.0
        
        cpu_limits_found = 0
        cpu_requests_found = 0
        cpu_values = []
        
        for result in analysis_results:
            for finding in result.get('findings', []):
                finding_type = finding.get('type', '')
                
                if finding_type == 'cpu_limit':
                    cpu_limits_found += 1
                    cpu_value = finding.get('value', '')
                    cpu_values.append(('limit', cpu_value))
                    score += 25  # Base score for CPU limits
                
                elif finding_type == 'cpu_request':
                    cpu_requests_found += 1
                    cpu_value = finding.get('value', '')
                    cpu_values.append(('request', cpu_value))
                    score += 25  # Base score for CPU requests
        
        # Analyze CPU values for optimization
        for cpu_type, cpu_value in cpu_values:
            parsed_value = self._parse_cpu_value(cpu_value)
            if parsed_value:
                # Score based on reasonable CPU allocation
                if cpu_type == 'limit':
                    if parsed_value <= 1000:  # <= 1 CPU
                        score += 10
                    elif parsed_value <= 2000:  # <= 2 CPU
                        score += 5
                elif cpu_type == 'request':
                    if parsed_value <= 500:  # <= 0.5 CPU
                        score += 10
                    elif parsed_value <= 1000:  # <= 1 CPU
                        score += 5
        
        # Bonus for having both limits and requests
        if cpu_limits_found > 0 and cpu_requests_found > 0:
            score += 15
        
        return min(score, max_score)
    
    def _calculate_memory_optimization_score(self, analysis_results: List[Dict[str, Any]]) -> float:
        """Calculate memory optimization score."""
        score = 0.0
        max_score = 100.0
        
        memory_limits_found = 0
        memory_requests_found = 0
        memory_values = []
        
        for result in analysis_results:
            for finding in result.get('findings', []):
                finding_type = finding.get('type', '')
                
                if finding_type == 'memory_limit':
                    memory_limits_found += 1
                    memory_value = finding.get('value', '')
                    memory_values.append(('limit', memory_value))
                    score += 25  # Base score for memory limits
                
                elif finding_type == 'memory_request':
                    memory_requests_found += 1
                    memory_value = finding.get('value', '')
                    memory_values.append(('request', memory_value))
                    score += 25  # Base score for memory requests
        
        # Analyze memory values for optimization
        for memory_type, memory_value in memory_values:
            parsed_value = self._parse_memory_value(memory_value)
            if parsed_value:
                # Score based on reasonable memory allocation
                if memory_type == 'limit':
                    if parsed_value <= 1024:  # <= 1Gi
                        score += 10
                    elif parsed_value <= 2048:  # <= 2Gi
                        score += 5
                elif memory_type == 'request':
                    if parsed_value <= 512:  # <= 512Mi
                        score += 10
                    elif parsed_value <= 1024:  # <= 1Gi
                        score += 5
        
        # Bonus for having both limits and requests
        if memory_limits_found > 0 and memory_requests_found > 0:
            score += 15
        
        return min(score, max_score)
    
    def _calculate_resource_efficiency_score(self, analysis_results: List[Dict[str, Any]]) -> float:
        """Calculate resource efficiency score."""
        score = 0.0
        max_score = 100.0
        
        deployments_found = 0
        replicas_count = 0
        
        for result in analysis_results:
            for finding in result.get('findings', []):
                finding_type = finding.get('type', '')
                
                if finding_type == 'replicas':
                    deployments_found += 1
                    replicas = finding.get('value', 1)
                    replicas_count += replicas
                    
                    # Score based on replica count (not too many, not too few)
                    if replicas == 1:
                        score += 15  # Single replica is fine for some apps
                    elif 2 <= replicas <= 5:
                        score += 25  # Good range for most apps
                    elif replicas <= 10:
                        score += 15  # Acceptable but might be high
                    else:
                        score += 5   # Might be excessive
        
        # Check for resource limits and requests
        has_limits = any(
            finding.get('type') in ['cpu_limit', 'memory_limit']
            for result in analysis_results
            for finding in result.get('findings', [])
        )
        
        has_requests = any(
            finding.get('type') in ['cpu_request', 'memory_request']
            for result in analysis_results
            for finding in result.get('findings', [])
        )
        
        if has_limits:
            score += 20  # Resource limits prevent resource exhaustion
        
        if has_requests:
            score += 20  # Resource requests help with scheduling
        
        # Bonus for balanced configuration
        if has_limits and has_requests:
            score += 10
        
        return min(score, max_score)
    
    def _calculate_security_score(self, analysis_results: List[Dict[str, Any]]) -> float:
        """Calculate security score."""
        score = 50.0  # Base score
        max_score = 100.0
        
        # Check for security-related configurations
        security_indicators = 0
        
        for result in analysis_results:
            file_type = result.get('file_type', '')
            
            # Docker security checks
            if file_type == 'docker':
                findings = result.get('findings', [])
                for finding in findings:
                    if finding.get('type') == 'base_image':
                        base_image = finding.get('value', '')
                        # Check for official images
                        if any(official in base_image.lower() for official in ['alpine', 'ubuntu', 'debian', 'node']):
                            security_indicators += 1
                            score += 10
            
            # Kubernetes security checks
            elif file_type == 'kubernetes':
                findings = result.get('findings', [])
                for finding in findings:
                    if finding.get('type') == 'service_type':
                        service_type = finding.get('value', '')
                        if service_type == 'ClusterIP':
                            security_indicators += 1
                            score += 15  # ClusterIP is more secure than NodePort/LoadBalancer
        
        # Bonus for multiple security indicators
        if security_indicators >= 2:
            score += 10
        
        return min(score, max_score)
    
    def _calculate_monitoring_score(self, analysis_results: List[Dict[str, Any]]) -> float:
        """Calculate monitoring score."""
        score = 0.0
        max_score = 100.0
        
        # Check for monitoring-related configurations
        monitoring_indicators = 0
        
        for result in analysis_results:
            findings = result.get('findings', [])
            
            for finding in findings:
                finding_type = finding.get('type', '')
                
                # HPA metrics indicate monitoring
                if finding_type == 'hpa_metric':
                    monitoring_indicators += 1
                    score += 30
                
                # Exposed ports might indicate monitoring endpoints
                elif finding_type == 'exposed_port':
                    port = finding.get('value', '')
                    if port in ['8080', '9090', '9100', '3000']:  # Common monitoring ports
                        monitoring_indicators += 1
                        score += 15
        
        # Check for monitoring-related files
        for result in analysis_results:
            file_path = result.get('file_path', '')
            if any(keyword in file_path.lower() for keyword in ['prometheus', 'grafana', 'monitoring', 'metrics']):
                monitoring_indicators += 1
                score += 25
        
        # Base score for having any monitoring configuration
        if monitoring_indicators > 0:
            score += 20
        
        return min(score, max_score)
    
    def _parse_cpu_value(self, cpu_value: str) -> int:
        """Parse CPU value to millicores."""
        if not cpu_value:
            return 0
        
        cpu_value = cpu_value.strip()
        
        # Handle millicores (e.g., "500m")
        if cpu_value.endswith('m'):
            try:
                return int(cpu_value[:-1])
            except ValueError:
                return 0
        
        # Handle cores (e.g., "1", "0.5")
        try:
            cores = float(cpu_value)
            return int(cores * 1000)
        except ValueError:
            return 0
    
    def _parse_memory_value(self, memory_value: str) -> int:
        """Parse memory value to MiB."""
        if not memory_value:
            return 0
        
        memory_value = memory_value.strip().upper()
        
        # Handle different units
        if memory_value.endswith('GI'):
            try:
                return int(float(memory_value[:-2]) * 1024)
            except ValueError:
                return 0
        elif memory_value.endswith('G'):
            try:
                return int(float(memory_value[:-1]) * 1024)
            except ValueError:
                return 0
        elif memory_value.endswith('MI'):
            try:
                return int(memory_value[:-2])
            except ValueError:
                return 0
        elif memory_value.endswith('M'):
            try:
                return int(memory_value[:-1])
            except ValueError:
                return 0
        else:
            # Assume MiB if no unit
            try:
                return int(memory_value)
            except ValueError:
                return 0
