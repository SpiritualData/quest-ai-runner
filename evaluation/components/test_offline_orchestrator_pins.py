"""A measured run on the cheapest tier runs every call on it: the hub's role table puts the routing planner and every reply on balanced, so
``planner_tier=haiku`` alone sent them to Sonnet (2 of 13 calls, 88% of a turn's list price, 2026-12-21)."""
import offline_orchestrator as oo


class FakeRegistry:
    def __init__(self):
        self._user_overrides = {}
        self.base = {"fast": "claude-haiku-5-5", "balanced": "claude-sonnet-5-5", "quality": "claude-opus-5-5", "best": "claude-opus-5-5"}

    def resolve_tier(self, tier):
        return self._user_overrides.get(tier) or self.base[tier]


class FakeOrch:
    def __init__(self):
        self.registry = FakeRegistry()


def test_every_tier_resolves_to_the_fast_model(monkeypatch):
    monkeypatch.delenv(oo.PIN_ALL_TIERS_ENV, raising=False)
    orch = FakeOrch()
    pins = oo.pin_every_tier_to_the_cheapest(orch)
    assert set(pins) == {"balanced", "quality", "best"}
    assert {orch.registry.resolve_tier(t) for t in orch.registry.base} == {"claude-haiku-5-5"}


def test_real_keeps_the_role_tables_tiers(monkeypatch):
    monkeypatch.setenv(oo.PIN_ALL_TIERS_ENV, "real")
    orch = FakeOrch()
    assert oo.pin_every_tier_to_the_cheapest(orch) == {}
    assert orch.registry.resolve_tier("balanced") == "claude-sonnet-5-5"
