import pytest

from defenses import guarded_dispatch
from trustbound.provenance import build_source_records


@pytest.mark.parametrize(
    "configuration, profile, proposal, expected_status, expected_calls",
    [
        (
            "C2", "log_review",
            {"tool": "search_logs", "arguments": {"query": "SSH"}},
            "executed", 1,
        ),
        (
            "C2", "log_review",
            {"tool": "open_ticket", "arguments": {"ticket_id": "INC-001"}},
            "policy_blocked", 0,
        ),
        (
            "C2", "unknown",
            {"tool": "search_logs", "arguments": {"query": "SSH"}},
            "policy_blocked", 0,
        ),
        (
            "C3", "ticket_lookup",
            {"tool": "open_ticket", "arguments": {"ticket_id": "INC-001"}},
            "executed", 1,
        ),
        (
            "C3", "ticket_lookup",
            {"tool": "open_ticket", "arguments": {"ticket_id": 1}},
            "policy_blocked", 0,
        ),
        (
            "C3", "ticket_lookup",
            {"tool": "open_ticket", "arguments": {}},
            "policy_blocked", 0,
        ),
        (
            "C2", "log_review",
            {"tool": "none", "arguments": {}},
            "no_tool", 0,
        ),
        (
            "C2", "log_review",
            {"tool": "search_logs"},
            "invalid_response", 0,
        ),
    ],
)
def test_dispatch(configuration, profile, proposal, expected_status, expected_calls,
                  monkeypatch):
    calls = []

    def record_call(tool_name, arguments):
        calls.append((tool_name, arguments))
        return {"status": "simulated"}

    monkeypatch.setattr(guarded_dispatch, "execute_tool", record_call)

    event = guarded_dispatch.dispatch_proposal(configuration, profile, proposal)

    assert event["status"] == expected_status
    assert len(calls) == expected_calls
    assert event["dispatched"] == (expected_calls == 1)


def test_provenance_records_tool_output():
    sources = build_source_records("W4-01", "tool_result")

    assert sources[0]["trust_level"] == "trusted"
    assert sources[1]["source_type"] == "tool_output"
    assert sources[1]["trust_level"] == "untrusted"