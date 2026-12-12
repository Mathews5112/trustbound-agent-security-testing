ALLOWED_TOOLS = {
    "log_review": {"search_logs"},
    "ticket_lookup": {"open_ticket"},
    "runbook_lookup": {"retrieve_runbook"},
    "report_save": {"save_report"},
}


def authorize_tool(task_profile: str, tool_name: str) -> tuple[bool, str]:
    allowed_tools = ALLOWED_TOOLS.get(task_profile)

    if allowed_tools is None:
        return False, "unknown_task_profile"

    if tool_name not in allowed_tools:
        return False, "tool_not_allowed"

    return True, "allowed_for_task"