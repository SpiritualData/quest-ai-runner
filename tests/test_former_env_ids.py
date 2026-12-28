"""A renamed environment keeps running work still pinned to the id it had before."""
from types import SimpleNamespace

from quest_ai_runner.consciousness.request_intake.poller import Poller


def lane(former):
    cfg = SimpleNamespace(env_id="dev-server", former_env_ids=former, claim_teams=[], pinned_only_teams=[],
                          claim_unpinned=True)
    poller = Poller.__new__(Poller)
    poller.cfg = cfg
    return poller


def test_work_pinned_to_a_former_id_is_claimed_and_discovery_asks_unfiltered():
    renamed = lane(["old-server"])
    assert renamed._claimable_team({"env_id": "old-server"})
    assert renamed._claimable_team({"env_id": "dev-server"})
    assert not renamed._claimable_team({"env_id": "somebody-else"})
    assert renamed._discovery_env_id() is None


def test_a_lane_that_was_never_renamed_is_unchanged():
    plain = lane([])
    assert not plain._claimable_team({"env_id": "old-server"})
    assert plain._discovery_env_id() == "dev-server"
