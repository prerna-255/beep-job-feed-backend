from fastapi.testclient import TestClient

from jobfeed.feed import is_fresher, search
from main import app, get_jobs

client = TestClient(app)


def test_example_endpoint():
    response = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")
    jobs = response.json()
    assert jobs
    assert jobs == search(get_jobs(), city="Pune", role_contains="analyst")
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() and is_fresher(j) for j in jobs)
    assert [j["posted_on"] for j in jobs] == sorted((j["posted_on"] for j in jobs), reverse=True)


def test_default_and_all_experience():
    default = client.get("/jobs").json()
    all_jobs = client.get("/jobs", params={"fresher_only": "false"}).json()
    assert all(is_fresher(j) for j in default)
    assert len(all_jobs) > len(default)
    assert any(not is_fresher(j) for j in all_jobs)


def test_api_alias_and_no_results():
    assert client.get("/jobs?city=BANGALORE").json() == client.get("/jobs?city=Bengaluru").json()
    response = client.get("/jobs?q=astronaut")
    assert response.status_code == 200
    assert response.json() == []


def test_invalid_boolean_and_docs():
    assert client.get("/jobs?fresher_only=maybe").status_code == 422
    assert client.get("/docs").status_code == 200
    assert "/jobs" in client.get("/openapi.json").json()["paths"]
