#!/usr/bin/env python3
"""
Test script for DevOps Agent API
"""

import requests
import json
import time

API_BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_analyze_repo():
    """Test repository analysis"""
    print("\nTesting repository analysis...")
    
    # Test with a small public repository
    test_data = {
        "repo_url": "https://github.com/kubernetes/examples",
        "branch": "master"
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/analyze",
            json=test_data,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Repository analysis successful")
            print(f"   Repository: {result['repo_url']}")
            print(f"   Branch: {result['branch']}")
            print(f"   Overall Score: {result['score']:.1f}")
            print(f"   Files Analyzed: {len(result['analysis_results'])}")
            
            # Print metrics breakdown
            metrics = result['metrics']
            print(f"   Autoscaling Score: {metrics['autoscaling_score']:.1f}")
            print(f"   CPU Optimization: {metrics['cpu_optimization_score']:.1f}")
            print(f"   Memory Optimization: {metrics['memory_optimization_score']:.1f}")
            print(f"   Resource Efficiency: {metrics['resource_efficiency_score']:.1f}")
            print(f"   Security Score: {metrics['security_score']:.1f}")
            print(f"   Monitoring Score: {metrics['monitoring_score']:.1f}")
            
            return True
        else:
            print(f"❌ Repository analysis failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Repository analysis failed: {e}")
        return False

def test_metrics_weights():
    """Test metrics weights endpoint"""
    print("\nTesting metrics weights endpoint...")
    try:
        response = requests.get(f"{API_BASE_URL}/metrics/weights")
        if response.status_code == 200:
            result = response.json()
            print("✅ Metrics weights retrieved")
            print(f"   Weights: {result['metric_weights']}")
            return True
        else:
            print(f"❌ Metrics weights failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Metrics weights failed: {e}")
        return False

def test_supported_files():
    """Test supported files endpoint"""
    print("\nTesting supported files endpoint...")
    try:
        response = requests.get(f"{API_BASE_URL}/supported-files")
        if response.status_code == 200:
            result = response.json()
            print("✅ Supported files retrieved")
            print(f"   Extensions: {list(result['supported_extensions'])}")
            print(f"   Patterns: {result['supported_patterns']}")
            return True
        else:
            print(f"❌ Supported files failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Supported files failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting DevOps Agent API Tests")
    print("=" * 50)
    
    # Wait for service to start
    print("Waiting for service to start...")
    time.sleep(2)
    
    tests = [
        test_health,
        test_metrics_weights,
        test_supported_files,
        test_analyze_repo
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"Tests completed: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All tests passed!")
    else:
        print("❌ Some tests failed")
        exit(1)

if __name__ == "__main__":
    main()
