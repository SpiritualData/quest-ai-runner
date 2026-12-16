"""A scripted stand-in model sees only the calls a case scripts, so Route a Request is pinned to the arm that adds none (``planner_derived``) through ESOI's selection environment variable,
the cascade a deployment's choice goes through. The end-to-end arm that measures the path-first call selects its arm itself (``qar_live@route_arm=...``, through ``esoi.override``)."""
import pytest


@pytest.fixture(autouse=True)
def route_a_request_is_the_planner(monkeypatch):
    monkeypatch.setenv("ESOI_SELECT_ROUTE_A_REQUEST", "planner_derived")
