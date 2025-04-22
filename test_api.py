#!/usr/bin/env python3
"""Test script for the URL Crawler API"""

import json
import sys

import requests

BASE_URL = "https://bnu7f6qh1b.execute-api.eu-west-3.amazonaws.com"


def test_root_endpoint():
    """Test the API root endpoint"""
    url = f"{BASE_URL}/api/v0"
    print(f"Testing API root endpoint: {url}")

    try:
        response = requests.get(url)
        print(f"Status code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False


def test_crawler_endpoint():
    """Test the crawler endpoint with a sample URL"""
    url = f"{BASE_URL}/api/v0/list_links"
    test_data = {"url": "https://superlinear.eu/", "depth": 1}

    print(f"\nTesting crawler endpoint: {url}")
    print(f"Request data: {json.dumps(test_data, indent=2)}")

    try:
        response = requests.post(url, json=test_data)
        print(f"Status code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False


def main():
    """Main function to run all tests"""
    print("=== URL Crawler API Test ===\n")

    root_success = test_root_endpoint()
    crawler_success = test_crawler_endpoint()

    print("\n=== Test Summary ===")
    print(f"Root endpoint: {'✅ PASS' if root_success else '❌ FAIL'}")
    print(f"Crawler endpoint: {'✅ PASS' if crawler_success else '❌ FAIL'}")

    # Exit with appropriate code
    if root_success and crawler_success:
        print("\nAll tests passed! 🎉")
        return 0
    else:
        print("\nSome tests failed! 😔")
        return 1


if __name__ == "__main__":
    sys.exit(main())
