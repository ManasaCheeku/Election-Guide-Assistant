import requests

BASE = "http://127.0.0.1:8080"

def test_register():
    res = requests.post(f"{BASE}/register", json={
        "name": "Test User",
        "email": "test@gmail.com",
        "phone": "9876543210"
    })

    assert res.status_code == 201
    data = res.json()
    print("Register:", data)
    return data["application_id"]

def test_track(app_id):
    res = requests.get(f"{BASE}/track/{app_id}")
    assert res.status_code == 200
    print("Track:", res.json())

def run_tests():
    app_id = test_register()
    test_track(app_id)
    print("All tests passed")

if __name__ == "__main__":
    run_tests()