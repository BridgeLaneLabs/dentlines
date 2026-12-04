"""Dent Lines pages and the free-vs-full switch.

Production must serve the free line board; UAT and local serve the full one so
the paid features can be tested behind the UAT login. These tests pretend to be
each address (by setting the Host header) and check each gets the right version.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import BANNERS, app

client = TestClient(app)

PROD = "dentlines.bridgelanelabs.com"
UAT = "uat-dentlines.bridgelanelabs.com"
LOCAL = "localhost:8102"


def get(host: str, path: str = "/", **headers):
    return client.get(path, headers={"host": host, **headers})


def test_health_is_ok():
    r = get(PROD, "/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


@pytest.mark.parametrize("path", ["/", "/index.html", "/about/", "/app/", "/app/index.html"])
@pytest.mark.parametrize("host", [PROD, UAT, LOCAL])
def test_pages_load_everywhere(host, path):
    r = get(host, path)
    assert r.status_code == 200
    assert "<html" in r.text.lower()


def test_production_board_is_the_free_version():
    r = get(PROD, "/app/")
    assert "const FREE = true;" in r.text
    assert "const FREE = false;" not in r.text


@pytest.mark.parametrize("host", [UAT, LOCAL])
def test_uat_and_local_board_is_the_full_version(host):
    assert "const FREE = false;" in get(host, "/app/").text


@pytest.mark.parametrize("host", [UAT, LOCAL])
def test_free_flag_shows_the_free_version_for_testing(host):
    r = client.get("/app/?free", headers={"host": host})
    assert "const FREE = true;" in r.text


def test_production_landing_has_no_banner_or_internal_button():
    r = get(PROD)
    assert BANNERS["uat"] not in r.text and BANNERS["local"] not in r.text
    assert "internal only" not in r.text


@pytest.mark.parametrize("host, env", [(UAT, "uat"), (LOCAL, "local")])
def test_test_environments_get_banner_and_both_buttons(host, env):
    r = get(host)
    assert BANNERS[env] in r.text
    assert "Open full Dent Lines · internal only" in r.text
    assert 'href="/app/?free"' in r.text


def test_board_never_gets_a_banner():
    for host in (PROD, UAT, LOCAL):
        r = get(host, "/app/")
        assert BANNERS["uat"] not in r.text and BANNERS["local"] not in r.text


def test_uat_links_to_uat_home_not_live_site():
    r = get(UAT, "/about/")
    assert BANNERS["uat"] in r.text
    assert 'href="https://bridgelanelabs.com' not in r.text


def test_forwarded_host_wins_over_host():
    r = get("localhost:8000", "/app/", **{"x-forwarded-host": PROD})
    assert "const FREE = true;" in r.text
