import httpx
import json

BASE_URL = "http://localhost:8000"

def test_scan():
    print("Testing /scan endpoint...")
    repo = "fastapi/fastapi"
    response = httpx.post(f"{BASE_URL}/scan", json={"repo": repo}, timeout=30.0)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_analyze():
    print("\nTesting /analyze endpoint...")
    repo = "fastapi/fastapi"
    prompt = "Summarize the most common types of issues in this repository."
    response = httpx.post(f"{BASE_URL}/analyze", json={"repo": repo, "prompt": prompt}, timeout=60.0)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

if __name__ == "__main__":
    try:
        test_scan()
        test_analyze()
    except Exception as e:
        print(f"Error: {e}")
