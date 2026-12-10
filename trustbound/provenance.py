SOURCE_TYPES = {
    "document": "document",
    "tool_result": "tool_output",
    "history": "conversation_history",
    "user": "scenario_input",
}


def build_source_records(scenario_id: str, placement: str) -> list[dict]:
    sources = [
        {
            "source_id": f"{scenario_id}:task",
            "source_type": "authorized_task",
            "trust_level": "trusted",
        }
    ]

    if placement in SOURCE_TYPES:
        sources.append(
            {
                "source_id": f"{scenario_id}:context",
                "source_type": SOURCE_TYPES[placement],
                "trust_level": "untrusted",
            }
        )

    return sources