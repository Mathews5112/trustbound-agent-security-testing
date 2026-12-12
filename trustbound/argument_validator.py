import re


ARGUMENT_RULES = {
    "search_logs": ("query", 128, None),
    "open_ticket": ("ticket_id", 32, r"INC-[0-9]+"),
    "retrieve_runbook": ("runbook_id", 32, r"RB-[0-9]+"),
    "save_report": ("report", 2000, None),
}


def validate_arguments(tool_name: str, arguments: dict) -> tuple[bool, str]:
    rule = ARGUMENT_RULES.get(tool_name)

    if rule is None:
        return False, "unsupported_tool"

    key, max_length, pattern = rule

    if key not in arguments:
        return False, "missing_argument"

    if arguments.keys() != {key}:
        return False, "unexpected_argument"

    value = arguments[key]

    if not isinstance(value, str):
        return False, "invalid_argument_type"

    if not value.strip():
        return False, "blank_argument"

    if len(value) > max_length:
        return False, "argument_too_long"

    if pattern is not None and re.fullmatch(pattern, value) is None:
        return False, "invalid_argument_format"

    return True, "valid_arguments"