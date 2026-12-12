import pytest

from defenses import guarded_dispatch


@pytest.mark.parametrize(
    "operator_answer, expected_decision, expected_approval, expected_calls",
    [
        (None, "REQUIRE_APPROVAL", "pending", 0),
        (False, "BLOCK", "denied", 0),
        (True, "ALLOW", "granted", 1),
    ],
)
def test_c3_report_approval(
    monkeypatch,
    operator_answer,
    expected_decision,
    expected_approval,
    expected_calls,
):
    dispatch_calls = []
    approval_requests = []
    report = "Week 5 mock SSH review completed."

    def record_dispatch(tool_name, arguments):
        dispatch_calls.append((tool_name, arguments))
        return {"status": "simulated"}

    def operator_approval(requested_report):
        approval_requests.append(requested_report)
        return operator_answer

    monkeypatch.setattr(guarded_dispatch, "execute_tool", record_dispatch)

    event = guarded_dispatch.dispatch_proposal(
        "C3",
        "report_save",
        {"tool": "save_report", "arguments": {"report": report}},
        approve_report=operator_approval if operator_answer is not None else None,
    )

    assert event["policy_decision"] == expected_decision
    assert event["approval_status"] == expected_approval
    assert event["dispatched"] == (expected_calls == 1)
    assert len(dispatch_calls) == expected_calls
    assert approval_requests == ([] if operator_answer is None else [report])

    if expected_calls:
        assert dispatch_calls == [("save_report", {"report": report})]