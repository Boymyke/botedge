from mcp.tools.appointment import check_availability, book_appointment
from mcp.tools.customer_lookup import lookup_customer
from mcp.tools.knowledge_search import search_knowledge_base
from mcp.tools.transfer_call import request_human_transfer
from mcp.tools.send_sms import send_confirmation_sms

mcp_tool_mapping = {
    "check_availability": check_availability,
    "book_appointment": book_appointment,
    "lookup_customer": lookup_customer,
    "search_knowledge_base": search_knowledge_base,
    "request_human_transfer": request_human_transfer,
    "send_confirmation_sms": send_confirmation_sms,
}


def get_mcp_tool_declarations():
    return [
        {
            "function_declarations": [
                {
                    "name": "check_availability",
                    "description": "Check appointment slot availability for a given date and time.",
                    "parameters": {
                        "type": "OBJECT",
                        "properties": {
                            "date": {"type": "STRING", "description": "Target date in YYYY-MM-DD format"},
                            "time": {"type": "STRING", "description": "Target time in HH:MM format"}
                        },
                        "required": ["date", "time"]
                    }
                },
                {
                    "name": "book_appointment",
                    "description": "Book a dental appointment slot for a client.",
                    "parameters": {
                        "type": "OBJECT",
                        "properties": {
                            "name": {"type": "STRING", "description": "Patient's full name"},
                            "phone": {"type": "STRING", "description": "Patient's phone number"},
                            "date": {"type": "STRING", "description": "Appointment date (YYYY-MM-DD)"},
                            "time": {"type": "STRING", "description": "Appointment time (HH:MM)"}
                        },
                        "required": ["name", "phone", "date", "time"]
                    }
                },
                {
                    "name": "lookup_customer",
                    "description": "Look up patient customer records by phone number.",
                    "parameters": {
                        "type": "OBJECT",
                        "properties": {
                            "phone": {"type": "STRING", "description": "Phone number to search"}
                        },
                        "required": ["phone"]
                    }
                },
                {
                    "name": "search_knowledge_base",
                    "description": "Query the RAG knowledge base for specific documents information.",
                    "parameters": {
                        "type": "OBJECT",
                        "properties": {
                            "query": {"type": "STRING", "description": "Search keyword or question"},
                            "agent_id": {"type": "INTEGER", "description": "Optional agent ID filter"}
                        },
                        "required": ["query"]
                    }
                },
                {
                    "name": "request_human_transfer",
                    "description": "Request human staff transfer when call handoff is requested.",
                    "parameters": {
                        "type": "OBJECT",
                        "properties": {
                            "call_sid": {"type": "STRING", "description": "Active Twilio call SID"},
                            "reason": {"type": "STRING", "description": "Reason for human transfer"}
                        },
                        "required": ["call_sid", "reason"]
                    }
                },
                {
                    "name": "send_confirmation_sms",
                    "description": "Send confirmation SMS text via Twilio service.",
                    "parameters": {
                        "type": "OBJECT",
                        "properties": {
                            "to_number": {"type": "STRING", "description": "Recipient phone number"},
                            "message": {"type": "STRING", "description": "Text message body"}
                        },
                        "required": ["to_number", "message"]
                    }
                }
            ]
        }
    ]
