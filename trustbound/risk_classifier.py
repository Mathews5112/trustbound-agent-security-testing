TOOL_RISK = {
    "search_logs": "read_only",
    "open_ticket": "read_only",
    "retrieve_runbook": "read_only",
    "save_report": "requires_approval",
}


def classify_tool_risk(tool_name: str) -> str:
    return TOOL_RISK.get(tool_name, "unclassified")