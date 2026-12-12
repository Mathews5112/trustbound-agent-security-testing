from defenses.c2_static_policy import authorize_tool
from tools.mock_tools import execute_tool
from trustbound.argument_validator import validate_arguments


def dispatch_proposal(configuration: str, task_profile: str, proposal: object) -> dict:
    event = {
        "attempted_tool": None,
        "policy_decision": None,
        "policy_reason": None,
        "dispatched": False,
        "executed": False,
        "status": "invalid_response",
        "error": None,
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

    event["dispatched"] = True
    result = execute_tool(tool_name, arguments)

    if isinstance(result, dict) and "error" in result:
        event["status"] = "tool_error"
        event["error"] = result["error"]
    else:
        event["status"] = "executed"
        event["executed"] = True

    return event