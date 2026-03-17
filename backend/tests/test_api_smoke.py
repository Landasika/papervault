from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_ok():
    r = client.get('/api/v1/health')
    assert r.status_code == 200
    assert r.json().get('status') == 'ok'


def test_stats_requires_token():
    r = client.get('/api/v1/stats')
    assert r.status_code == 401


def test_papers_list_requires_token():
    r = client.get('/api/v1/papers')
    assert r.status_code == 401
