import urllib.request
import urllib.error
import json
import os

BASE = "http://localhost:8000"
PASS = "\u2705 PASS"
FAIL = "\u274c FAIL"

def post(path, data):
    req = urllib.request.Request(
        BASE + path,
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    resp = urllib.request.urlopen(req, timeout=15)
    return json.loads(resp.read()), resp.getcode()

def test_backend_alive():
    print("\n--- TEST 1: Backend Server Health ---")
    try:
        resp = urllib.request.urlopen(BASE + "/docs", timeout=5)
        print(f"{PASS} Backend is running on port 8000 (HTTP {resp.getcode()})")
        return True
    except Exception as e:
        print(f"{FAIL} Backend not reachable: {e}")
        return False

def test_submit_profile_valid():
    print("\n--- TEST 2: Form Submission (valid data) ---")
    try:
        data, code = post("/submit-profile", {
            "name": "Ronak Test",
            "city": "Pune",
            "mobile": "9876543210",
            "inquiry": "Fees Structure"
        })
        if data.get("status") == "success":
            print(f"{PASS} Profile submitted successfully (HTTP {code})")
        else:
            print(f"{FAIL} Unexpected response: {data}")
    except Exception as e:
        print(f"{FAIL} Error: {e}")

def test_submit_profile_invalid_mobile():
    print("\n--- TEST 3: Form Validation (invalid mobile) ---")
    try:
        post("/submit-profile", {
            "name": "Bad User",
            "city": "Mumbai",
            "mobile": "123",       # only 3 digits — should be rejected
            "inquiry": "Exam Rules"
        })
        print(f"{FAIL} Should have been rejected but wasn't!")
    except urllib.error.HTTPError as e:
        if e.code == 400:
            body = json.loads(e.read())
            print(f"{PASS} Invalid mobile correctly rejected (400): {body['detail']}")
        else:
            print(f"{FAIL} Wrong error code: {e.code}")

def test_submit_profile_empty_fields():
    print("\n--- TEST 4: Form Validation (empty name) ---")
    try:
        post("/submit-profile", {
            "name": "",
            "city": "Pune",
            "mobile": "9876543210",
            "inquiry": "Syllabus details"
        })
        print(f"{FAIL} Should have been rejected but wasn't!")
    except urllib.error.HTTPError as e:
        if e.code == 400:
            body = json.loads(e.read())
            print(f"{PASS} Empty field correctly rejected (400): {body['detail']}")
        else:
            print(f"{FAIL} Wrong error code: {e.code}")

def test_csv_written():
    print("\n--- TEST 5: CSV Lead Log File ---")
    csv_path = os.path.join("data", "submissions.csv")
    if os.path.exists(csv_path):
        with open(csv_path, encoding="utf-8") as f:
            lines = f.readlines()
        print(f"{PASS} submissions.csv exists with {len(lines)-1} submission(s)")
        print(f"       Header  : {lines[0].strip()}")
        print(f"       Latest  : {lines[-1].strip()}")
    else:
        print(f"{FAIL} submissions.csv not found at {csv_path}")

def test_chat_endpoint():
    print("\n--- TEST 6: Chat / RAG Endpoint ---")
    try:
        data, code = post("/chat", {"query": "What is the fee structure?"})
        answer = data.get("answer", "")
        sources = data.get("sources", [])
        if answer:
            preview = answer[:120].replace("\n", " ")
            print(f"{PASS} Chat responded (HTTP {code})")
            print(f"       Preview : {preview}...")
            print(f"       Sources : {sources[:2]}")
        else:
            print(f"{FAIL} Empty answer returned")
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print(f"\u26a0\ufe0f  RATE LIMITED (429) - API quota exceeded, not a code error")
        else:
            print(f"{FAIL} HTTP {e.code}: {e.read()}")
    except Exception as e:
        print(f"{FAIL} Error: {e}")

def test_frontend_alive():
    print("\n--- TEST 7: Frontend Dev Server (Vite) ---")
    try:
        resp = urllib.request.urlopen("http://localhost:5173", timeout=5)
        print(f"{PASS} Frontend running on port 5173 (HTTP {resp.getcode()})")
    except Exception as e:
        print(f"{FAIL} Frontend not reachable: {e}")

if __name__ == "__main__":
    print("=" * 55)
    print("   CollegeHub Application - Full End-to-End Test")
    print("=" * 55)

    if not test_backend_alive():
        print("\nBackend is down. Please start it first.")
        exit(1)

    test_submit_profile_valid()
    test_submit_profile_invalid_mobile()
    test_submit_profile_empty_fields()
    test_csv_written()
    test_chat_endpoint()
    test_frontend_alive()

    print("\n" + "=" * 55)
    print("   Testing Complete!")
    print("=" * 55)
