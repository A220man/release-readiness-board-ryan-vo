"""Tests for release comparison and trending functionality."""

import pytest
import pytest_asyncio
from app.core.database import DatabaseManager
from app.services.comparison import ComparisonService
from .test_api_sessions import client, login


@pytest_asyncio.fixture
async def manager(tmp_path):
    m = DatabaseManager(str(tmp_path / "comparison_test.db"))
    await m.connect()
    await m.init_db()
    yield m
    await m.close()


@pytest.mark.asyncio
async def test_compare_releases(manager):
    async with manager.get_connection() as db:
        from app.services.release_service import ReleaseService
        from app.services.criteria_service import CriteriaService
        from app.services.blocker_service import BlockerService
        svc = ReleaseService(db)
        criteria_svc = CriteriaService(db)
        blocker_svc = BlockerService(db)

        r1 = await svc.create_release(
            {"name": "Alpha", "version": "1.0.0", "description": "First release"},
            "analyst", "reviewer"
        )
        r2 = await svc.create_release(
            {"name": "Beta", "version": "2.0.0", "description": "Second release"},
            "analyst", "reviewer"
        )

        # Add criteria to both
        await criteria_svc.add_criterion({"release_id": r1["id"], "name": "Security", "category": "security", "required": True}, "analyst")
        await criteria_svc.add_criterion({"release_id": r1["id"], "name": "Performance", "category": "performance", "required": True}, "analyst")
        await criteria_svc.add_criterion({"release_id": r2["id"], "name": "Security", "category": "security", "required": True}, "analyst")
        await criteria_svc.add_criterion({"release_id": r2["id"], "name": "Reliability", "category": "reliability", "required": True}, "analyst")

        # Add evidence and pass one criterion in r2
        criteria_r2 = await criteria_svc.list_criteria(r2["id"])
        sec_criterion = criteria_r2[0]
        await criteria_svc.update_criterion(sec_criterion["id"], {"evidence": "Security tests pass"}, "analyst")
        await criteria_svc.review_criterion(sec_criterion["id"], "analyst", "passed", "analyst")

        # Add blockers
        await blocker_svc.create_blocker({"release_id": r1["id"], "title": "Blocker A", "description": "Desc", "severity": "critical"}, "analyst")
        await blocker_svc.create_blocker({"release_id": r2["id"], "title": "Blocker B", "description": "Desc", "severity": "high"}, "analyst")

        comp_svc = ComparisonService(db)
        result = await comp_svc.compare_releases(r1["id"], r2["id"])

        assert result is not None
        assert result["release_a"]["name"] == "Alpha"
        assert result["release_b"]["name"] == "Beta"
        assert len(result["criteria_delta"]) == 3  # Security, Performance, Reliability
        assert len(result["blocker_changes"]) == 2
        assert result["approval_diff"]["release_a"]["total"] == 0
        assert result["approval_diff"]["release_b"]["total"] == 0


@pytest.mark.asyncio
async def test_get_risk_trend(manager):
    async with manager.get_connection() as db:
        from app.services.release_service import ReleaseService
        svc = ReleaseService(db)

        await svc.create_release(
            {"name": "Release 1", "version": "1.0.0", "description": "First"},
            "analyst", "reviewer"
        )
        await svc.create_release(
            {"name": "Release 2", "version": "2.0.0", "description": "Second"},
            "analyst", "reviewer"
        )

        comp_svc = ComparisonService(db)
        trend = await comp_svc.get_risk_trend(10)

        assert len(trend) == 2
        assert "risk_score" in trend[0]
        assert "criteria_pass_rate" in trend[0]
        assert "open_blockers" in trend[0]


def test_api_comparison_endpoints(client):
    login(client, "analyst")
    r1 = client.post("/api/releases/", json={"name": "Gamma", "version": "1.0.0", "description": "Test"}).json()
    r2 = client.post("/api/releases/", json={"name": "Delta", "version": "2.0.0", "description": "Test"}).json()

    # Test list for comparison
    resp = client.get("/api/releases/comparison/list")
    assert resp.status_code == 200
    releases = resp.json()
    assert len(releases) >= 2

    # Test trend
    resp = client.get("/api/releases/comparison/trend?limit=5")
    assert resp.status_code == 200
    trend = resp.json()
    assert isinstance(trend, list)

    # Test compare (GET)
    resp = client.get(f"/api/releases/comparison/compare?a={r1['id']}&b={r2['id']}")
    assert resp.status_code == 200
    comparison = resp.json()
    assert "release_a" in comparison
    assert "release_b" in comparison
    assert "criteria_delta" in comparison
    assert "blocker_changes" in comparison
    assert "approval_diff" in comparison
    assert "risk_delta" in comparison

    # Test compare with non-existent release
    resp = client.get("/api/releases/comparison/compare?a=nonexistent&b=" + r2["id"])
    assert resp.status_code == 404


def test_api_comparison_different_criteria(client):
    """Test comparison API with releases that have different criteria sets."""
    login(client, "analyst")
    r1 = client.post("/api/releases/", json={"name": "Alpha", "version": "1.0.0"}).json()
    r2 = client.post("/api/releases/", json={"name": "Beta", "version": "2.0.0"}).json()
    
    # Add criterion to release A only (required)
    c1 = client.post("/api/criteria/", json={"release_id": r1["id"], "name": "Security regression", "category": "security", "required": True})
    assert c1.status_code == 201
    
    # Add criterion to release B only (optional)
    c2 = client.post("/api/criteria/", json={"release_id": r2["id"], "name": "Performance optimization", "category": "performance", "required": False})
    assert c2.status_code == 201
    
    # Compare releases
    resp = client.get(f"/api/releases/comparison/compare?a={r1['id']}&b={r2['id']}")
    assert resp.status_code == 200, resp.text
    comparison = resp.json()
    
    # Verify comparison structure
    assert "release_a" in comparison
    assert "release_b" in comparison
    assert "criteria_delta" in comparison
    assert "blocker_changes" in comparison
    assert "approval_diff" in comparison
    assert "risk_delta" in comparison
    
    # Verify criteria delta includes criteria from both releases
    criteria_delta = comparison["criteria_delta"]
    names = [c["name"] for c in criteria_delta]
    assert "Security regression" in names, f"Expected 'Security regression' in criteria delta, got {names}"
    assert "Performance optimization" in names, f"Expected 'Performance optimization' in criteria delta, got {names}"
    
    # Verify the criterion from release A has required=True
    a_criterion = next(c for c in criteria_delta if c["name"] == "Security regression")
    assert a_criterion["required"] is True, f"Expected required=True, got {a_criterion['required']!r}"
    assert a_criterion["status_a"] is not None, "Expected status_a to be set"
    assert a_criterion["status_b"] == "missing", f"Expected status_b='missing', got {a_criterion['status_b']!r}"
    assert a_criterion["changed"] is True, "Expected changed=True for criterion only in release A"
    
    # Verify the criterion from release B has required=False
    b_criterion = next(c for c in criteria_delta if c["name"] == "Performance optimization")
    assert b_criterion["required"] is False, f"Expected required=False, got {b_criterion['required']!r}"
    assert b_criterion["status_a"] == "missing", f"Expected status_a='missing', got {b_criterion['status_a']!r}"
    assert b_criterion["status_b"] is not None, "Expected status_b to be set"
    assert b_criterion["changed"] is True, "Expected changed=True for criterion only in release B"
@pytest.mark.asyncio
async def test_compare_releases_same_criteria_no_change(manager):
    """Test comparison when both releases have identical criteria."""
    async with manager.get_connection() as db:
        from app.services.release_service import ReleaseService
        from app.services.criteria_service import CriteriaService
        from app.services.blocker_service import BlockerService
        svc = ReleaseService(db)
        criteria_svc = CriteriaService(db)
        blocker_svc = BlockerService(db)

        r1 = await svc.create_release(
            {"name": "Alpha", "version": "1.0.0", "description": "First release"},
            "analyst", "reviewer"
        )
        r2 = await svc.create_release(
            {"name": "Beta", "version": "2.0.0", "description": "Second release"},
            "analyst", "reviewer"
        )

        # Add the SAME criterion to both releases with same required status
        await criteria_svc.add_criterion({
            "release_id": r1["id"], "name": "Security", "category": "security", "required": True
        }, "analyst")
        await criteria_svc.add_criterion({
            "release_id": r2["id"], "name": "Security", "category": "security", "required": True
        }, "analyst")

        # Review the criterion in r1 as passed
        criteria_r1 = await criteria_svc.list_criteria(r1["id"])
        sec_c1 = criteria_r1[0]
        await criteria_svc.update_criterion(sec_c1["id"], {"evidence": "Security tests pass"}, "analyst")
        await criteria_svc.review_criterion(sec_c1["id"], "analyst", "passed", "analyst")

        # Review the SAME criterion in r2 as passed (identical)
        criteria_r2 = await criteria_svc.list_criteria(r2["id"])
        sec_c2 = criteria_r2[0]
        await criteria_svc.update_criterion(sec_c2["id"], {"evidence": "Security tests pass"}, "analyst")
        await criteria_svc.review_criterion(sec_c2["id"], "analyst", "passed", "analyst")

        comp_svc = ComparisonService(db)
        result = await comp_svc.compare_releases(r1["id"], r2["id"])

        assert result is not None
        assert result["release_a"]["name"] == "Alpha"
        assert result["release_b"]["name"] == "Beta"
        # Should have exactly 1 criteria (Security) in the delta
        assert len(result["criteria_delta"]) == 1
        # The changed field should be False since both are identical
        security_delta = next(c for c in result["criteria_delta"] if c["name"] == "Security")
        assert security_delta["changed"] is False, \
            f"Expected changed=False for identical criteria, got {security_delta['changed']}"
        assert security_delta["status_a"] == "passed"
        assert security_delta["status_b"] == "passed"
        assert security_delta["required"] is True


def test_api_comparison_no_criteria(client):
    """Test comparison API with releases that have no criteria."""
    login(client, "analyst")
    r1 = client.post("/api/releases/", json={"name": "Alpha", "version": "1.0.0"}).json()
    r2 = client.post("/api/releases/", json={"name": "Beta", "version": "2.0.0"}).json()
    
    # Compare releases without adding any criteria
    resp = client.get(f"/api/releases/comparison/compare?a={r1['id']}&b={r2['id']}")
    assert resp.status_code == 200, resp.text
    comparison = resp.json()
    
    # Verify comparison structure
    assert "release_a" in comparison
    assert "release_b" in comparison
    assert "criteria_delta" in comparison
    assert "blocker_changes" in comparison
    assert "approval_diff" in comparison
    assert "risk_delta" in comparison
    
    # Verify criteria delta is empty when no criteria exist
    criteria_delta = comparison["criteria_delta"]
    assert len(criteria_delta) == 0, f"Expected empty criteria_delta, got {criteria_delta}"
    assert comparison["release_a"]["criteria_summary"]["total"] == 0
    assert comparison["release_b"]["criteria_summary"]["total"] == 0
