import urllib.request, urllib.parse, json

BASE = "http://localhost:8000"

# 1. Register (may already exist)
try:
    data = json.dumps({"username": "verifycheck", "email": "verifycheck@test.com", "password": "Test@1234", "full_name": "Test User"}).encode()
    req = urllib.request.Request(f"{BASE}/api/auth/register", data=data, headers={"Content-Type": "application/json"}, method="POST")
    r = urllib.request.urlopen(req)
    print("Register:", json.loads(r.read()))
except Exception as e:
    print("Register (might already exist):", e)

# 2. Login
try:
    data = urllib.parse.urlencode({"username": "verifycheck@test.com", "password": "Test@1234"}).encode()
    req = urllib.request.Request(f"{BASE}/api/auth/login", data=data, headers={"Content-Type": "application/x-www-form-urlencoded"}, method="POST")
    r = urllib.request.urlopen(req)
    resp = json.loads(r.read())
    token = resp.get("access_token")
    print("Login OK, token:", token[:30], "...")
except Exception as e:
    print("Login error:", e)
    token = None

# 3. Check stats
if token:
    try:
        req = urllib.request.Request(f"{BASE}/api/recommend/stats", headers={"Authorization": f"Bearer {token}"})
        r = urllib.request.urlopen(req)
        stats = json.loads(r.read())
        print("\n=== Platform Stats ===")
        print(f"  Total Scholarships in DB : {stats['total_scholarships']}")
        print(f"  Total Users in DB        : {stats['total_users']}")
        print(f"  TF-IDF Model Loaded      : {stats['model_loaded']}")
        print(f"  RandomForest Loaded      : {stats['predictor_loaded']}")
    except Exception as e:
        print("Stats error:", e)

# 4. Quick suggest test
if token:
    try:
        data = json.dumps({
            "gpa": 8.0, "income": 300000, "category": "General",
            "course": "Bachelors", "skills": "Engineering, Programming", "interests": "Technology"
        }).encode()
        req = urllib.request.Request(f"{BASE}/api/recommend/suggest", data=data,
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"}, method="POST")
        r = urllib.request.urlopen(req)
        results = json.loads(r.read())
        print(f"\n=== Suggest Results ({len(results)} matches) ===")
        for rec in results:
            print(f"  [{rec['match_score']}%] {rec['scholarship']['name']}")
    except Exception as e:
        print("Suggest error:", e)

# 5. Quick predict test
if token:
    try:
        data = json.dumps({
            "educationqualification": "UG",
            "gender": "Male",
            "community": "General",
            "religion": "Hindu",
            "ex_service_man": "No",
            "disability": "No",
            "sports_quota": "No",
            "annual_percentage": 85.0,
            "income": 300000,
            "country": "Yes"
        }).encode()
        req = urllib.request.Request(f"{BASE}/api/recommend/predict", data=data,
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"}, method="POST")
        r = urllib.request.urlopen(req)
        result = json.loads(r.read())
        print(f"\n=== ML Predictor Result ===")
        print(f"  Prediction : {result['prediction']}")
        print(f"  Score      : {result['score']}")
        print(f"  Message    : {result['message'][:80]}...")
    except Exception as e:
        print("Predict error:", e)
