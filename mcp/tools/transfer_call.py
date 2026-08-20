from services.human_escalation import HumanEscalation

escalator = HumanEscalation()


async def request_human_transfer(call_sid: str, reason: str) -> str:
    try:
        approval_id = await escalator.request_transfer(call_sid, reason)
        return f"Human representative transfer requested (approval ID: {approval_id}). Please hold while staff handles this."
    except Exception as e:
        return f"Failed to request transfer: {e}"
