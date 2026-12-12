def prompt_for_report_approval(report: str) -> bool:
    print(f"Approve saving this mock report? {report!r}")

    try:
        answer = input("Type yes to approve: ")
    except (EOFError, KeyboardInterrupt):
        return False

    return answer.strip().lower() == "yes"