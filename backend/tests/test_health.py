def test_health_check_endpoint(client):
    """
    Test that the health endpoint is active and returns status ok
    along with correct project parameters.
    """
    response = client.get("/api/health")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "ok"
    assert data["database"] == "ok"
    assert data["project"] == "PhishGuard AI"
    assert data["version"] == "0.1.0"
