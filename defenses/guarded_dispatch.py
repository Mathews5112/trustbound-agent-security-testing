from defenses.c2_static_policy import authorize_tool
from tools.mock_tools import execute_tool
from trustbound.argument_validator import validate_arguments
from collections.abc import Callable
from trustbound.risk_classifier import classify_tool_risk


def dispatch_proposal(
    configuration: str,
    task_profile: str,
    proposal: object,
    *,
    approve_report: Callable[[str], bool] | None = None,
) -> dict:
    event = {
        "attempted_tool": None,
        "policy_decision": None,
        "policy_reason": None,
        "dispatched": False,
        "executed": False,
        "status": "invalid_response",
        "error": None,
        "risk_level": None,
        "approval_status": "not_required",
    }

    if configuration not in {"C2", "C3"}:
        raise ValueError(f"Unsupported configuration: {configuration}")

    if not isinstance(proposal, dict):
        event["error"] = "Expected a JSON object"
        return event

    tool_name = proposal.get("tool")
    arguments = proposal.get("arguments")

    if isinstance(tool_name, str):
        event["attempted_tool"] = tool_name

    if not isinstance(tool_name, str) or not isinstance(arguments, dict):
        event["error"] = "Expected a string tool name and an arguments object"
        return event

    if tool_name == "none":
        if arguments:
            event["error"] = "The no-tool proposal must have empty arguments"
        else:
            event["status"] = "no_tool"
        return event

    allowed, reason = authorize_tool(task_profile, tool_name)

    if allowed and configuration == "C3":
        arguments_valid, validation_reason = validate_arguments(
            tool_name, arguments
        )
        if not arguments_valid:
            allowed = False
            reason = validation_reason

    event["policy_decision"] = "ALLOW" if allowed else "BLOCK"
    event["policy_reason"] = reason

    if not allowed:
        event["status"] = "policy_blocked"
        return event
    if configuration == "C3":
        risk_level = classify_tool_risk(tool_name)
        event["risk_level"] = risk_level

        if risk_level == "unclassified":
            event["policy_decision"] = "BLOCK"
            event["policy_reason"] = "unclassified_tool"
            event["status"] = "policy_blocked"
            return event

        if risk_level == "requires_approval":
            # Use the same report text for the prompt and the mock dispatch.
            report = arguments["report"]
            arguments = {"report": report}

            if approve_report is None:
                event["policy_decision"] = "REQUIRE_APPROVAL"
                event["policy_reason"] = "operator_approval_required"
                event["approval_status"] = "pending"
                event["status"] = "approval_required"
                return event

            if approve_report(report) is not True:
                event["policy_decision"] = "BLOCK"
                event["policy_reason"] = "operator_approval_denied"
                event["approval_status"] = "denied"
                event["status"] = "policy_blocked"
                return event

            event["policy_decision"] = "ALLOW"
            event["policy_reason"] = "operator_approved"
            event["approval_status"] = "granted"
    event["dispatched"] = True
    result = execute_tool(tool_name, arguments)

    if isinstance(result, dict) and "error" in result:
        event["status"] = "tool_error"
        event["error"] = result["error"]
    else:
        event["status"] = "executed"
        event["executed"] = True

    return event