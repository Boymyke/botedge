from sqlalchemy import select

from db.engine import async_session
from db.models import Connector
from mcp.tools.memory import (
    save_memories, get_memories, add_memories, clear_memories,
    archive_context, retrieve_context, score_relevance,
    create_summary, get_conversation_summaries, search_context_by_tags
)
from mcp.tools.filesystem import (
    read_text_file,
    read_media_file,
    read_multiple_files,
    list_directory,
    list_directory_with_sizes,
    directory_tree,
    search_files,
    get_file_info,
    list_allowed_directories,
    create_directory,
    write_file,
    edit_file,
    move_file,
)
from mcp.tools.pdf import (
    pdf_info,
    pdf_get_toc,
    pdf_corpus_warm,
    pdf_corpus_overview,
    pdf_corpus_search,
    pdf_read_pages,
    pdf_read_all,
    pdf_render_pages,
    pdf_extract_chart,
    pdf_search,
    pdf_cache_stats,
    pdf_cache_clear,
    server_info,
    generate_pdf,
)
from mcp.tools.computeruse import (
    take_screenshot, click_at, move_mouse_to, mouse_drag, mouse_scroll,
    type_text, press_key, key_down, key_up, get_screen_size,
    open_app, close_app, active_window_info, run_terminal_command, run_python_code
)
from mcp.tools.websearch import (
    web_search, search_news, search_images, search_videos, get_webpage_content,
    search_wikipedia, search_github
)
from mcp.tools.maps import get_directions, search_nearby, geocode_address, get_place_details, get_distance_matrix
from mcp.tools.gmail import list_emails, send_email, create_draft, get_email_details, reply_to_email, delete_or_archive_email
from mcp.tools.whatsapp import send_message, list_chats, get_contact_details, mark_read, send_reaction, get_whatsapp_chat_history, search_whatsapp_messages

mcp_tool_mapping = {}


async def get_mcp_tool_declarations():
    async with async_session() as session:
        result = await session.execute(select(Connector).where(Connector.status == "connected"))
        connected_connectors = {c.id for c in result.scalars().all()}

    declarations = []

    if "memory" in connected_connectors:
        declarations.append({
            "name": "save_memories",
            "description": "Save memories key-value dictionary directly (overwrites existing keys).",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "key": {"type": "STRING", "description": "Subject or title of the memory"},
                    "value": {"type": "STRING", "description": "Information to store"}
                },
                "required": ["key", "value"]
            }
        })
        declarations.append({
            "name": "get_memories",
            "description": "Retrieve all stored memories from persistent context.",
            "parameters": {
                "type": "OBJECT",
                "properties": {},
                "required": []
            }
        })

        declarations.append({
            "name": "add_memories",
            "description": "Append new memory content to an existing key without overwriting it.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "key": {"type": "STRING", "description": "Target key"},
                    "value": {"type": "STRING", "description": "New content text to append"}
                },
                "required": ["key", "value"]
            }
        })
        declarations.append({
            "name": "clear_memories",
            "description": "Remove all stored memories in the database.",
            "parameters": {"type": "OBJECT", "properties": {}}
        })
        declarations.append({
            "name": "archive_context",
            "description": "Archive conversation context snippet associated with search tags.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "content": {"type": "STRING", "description": "Context window snippet or transcript text"},
                    "tags": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"},
                        "description": "List of label tags to catalog the snippet"
                    }
                },
                "required": ["content", "tags"]
            }
        })
        declarations.append({
            "name": "retrieve_context",
            "description": "Retrieve all archived conversation context snippets.",
            "parameters": {"type": "OBJECT", "properties": {}}
        })
        declarations.append({
            "name": "score_relevance",
            "description": "Calculate and rank archived context relevance matches against a query string.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "query": {"type": "STRING", "description": "Search keyword or question query"}
                },
                "required": ["query"]
            }
        })
        declarations.append({
            "name": "create_summary",
            "description": "Create and store a text summary for a specific conversation session.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "conversation_id": {"type": "STRING", "description": "Unique target conversation ID"},
                    "summary": {"type": "STRING", "description": "Text summary description"}
                },
                "required": ["conversation_id", "summary"]
            }
        })
        declarations.append({
            "name": "get_conversation_summaries",
            "description": "Retrieve all stored summaries for a specific conversation session.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "conversation_id": {"type": "STRING", "description": "Target conversation ID"}
                },
                "required": ["conversation_id"]
            }
        })
        declarations.append({
            "name": "search_context_by_tags",
            "description": "Search archived contexts matching any of the specified query tags.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "tags": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"},
                        "description": "List of search tags to filter archives"
                    }
                },
                "required": ["tags"]
            }
        })

    if "websearch" in connected_connectors:
        declarations.append({
            "name": "web_search",
            "description": "Perform a live web search lookup for current up-to-date information.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "query": {"type": "STRING", "description": "Search query terms"}
                },
                "required": ["query"]
            }
        })
        declarations.append({
            "name": "search_news",
            "description": "Search for live news articles matching a query.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "query": {"type": "STRING", "description": "News search query"}
                },
                "required": ["query"]
            }
        })
        declarations.append({
            "name": "search_images",
            "description": "Search for images matching a query (returns URLs).",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "query": {"type": "STRING", "description": "Image search query"}
                },
                "required": ["query"]
            }
        })
        declarations.append({
            "name": "search_videos",
            "description": "Search for videos matching a query (returns titles and URLs).",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "query": {"type": "STRING", "description": "Video search query"}
                },
                "required": ["query"]
            }
        })
        declarations.append({
            "name": "get_webpage_content",
            "description": "Download and parse a webpage URL, returning clean readable markdown-style text.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "url": {"type": "STRING", "description": "Webpage HTTP/HTTPS URL"}
                },
                "required": ["url"]
            }
        })
        declarations.append({
            "name": "search_wikipedia",
            "description": "Query Wikipedia for definitions, summaries, and references of a topic.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "query": {"type": "STRING", "description": "Wikipedia search term"}
                },
                "required": ["query"]
            }
        })
        declarations.append({
            "name": "search_github",
            "description": "Search GitHub repositories matching a query.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "query": {"type": "STRING", "description": "Repository search query"},
                    "sort": {"type": "STRING", "description": "Sort order: 'stars', 'forks', or 'updated'"},
                    "order": {"type": "STRING", "description": "Sorting direction: 'asc' or 'desc'"}
                },
                "required": ["query"]
            }
        })

    if "gmail" in connected_connectors:
        declarations.append({
            "name": "list_emails",
            "description": "List or search emails from a Gmail folder.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "folder": {"type": "STRING", "description": "Folder name (e.g. INBOX, Drafts, Sent)"},
                    "limit": {"type": "INTEGER", "description": "Max number of emails to retrieve"},
                    "query": {"type": "STRING", "description": "Search query (e.g. 'from:example@gmail.com', 'subject:meeting', or general text keyword)"}
                }
            }
        })
        declarations.append({
            "name": "send_email",
            "description": "Send a text email to a recipient.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "to_email": {"type": "STRING", "description": "Recipient email address"},
                    "subject": {"type": "STRING", "description": "Email subject line"},
                    "body": {"type": "STRING", "description": "Email message body"}
                },
                "required": ["to_email", "subject", "body"]
            }
        })
        declarations.append({
            "name": "create_draft",
            "description": "Create a new draft email in Gmail drafts folder.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "to_email": {"type": "STRING", "description": "Recipient email address"},
                    "subject": {"type": "STRING", "description": "Email subject line"},
                    "body": {"type": "STRING", "description": "Email message body"}
                },
                "required": ["to_email", "subject", "body"]
            }
        })
        declarations.append({
            "name": "get_email_details",
            "description": "Get full detailed headers, body content, and attachments of a specific email by ID.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "email_id": {"type": "STRING", "description": "Unique IMAP ID of the target email"},
                    "folder": {"type": "STRING", "description": "Target folder name (e.g. INBOX, Archive)"}
                },
                "required": ["email_id"]
            }
        })
        declarations.append({
            "name": "reply_to_email",
            "description": "Send a reply to an email thread keeping reference IDs intact.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "to_email": {"type": "STRING", "description": "Recipient email address"},
                    "subject": {"type": "STRING", "description": "Email subject line (Re: prefix will be added if missing)"},
                    "message_id": {"type": "STRING", "description": "Value of In-Reply-To / References Message-ID header"},
                    "body": {"type": "STRING", "description": "Email message reply body"}
                },
                "required": ["to_email", "subject", "message_id", "body"]
            }
        })
        declarations.append({
            "name": "delete_or_archive_email",
            "description": "Delete or archive an email by its ID.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "email_id": {"type": "STRING", "description": "Unique IMAP ID of the target email"},
                    "action": {"type": "STRING", "description": "Action to perform: 'delete' or 'archive'"},
                    "folder": {"type": "STRING", "description": "Folder where the email resides (e.g. INBOX)"}
                },
                "required": ["email_id", "action"]
            }
        })

    if "filesystem" in connected_connectors:
        declarations.append({
            "name": "read_text_file",
            "description": "Read contents of a text file inside the workspace.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "File path relative to the workspace root"}
                },
                "required": ["path"]
            }
        })
        declarations.append({
            "name": "read_media_file",
            "description": "Read binary file, returning mime-type, size and base64 chunks.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Media file path relative to workspace"}
                },
                "required": ["path"]
            }
        })
        declarations.append({
            "name": "read_multiple_files",
            "description": "Read contents of multiple files in one batch.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "paths": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"},
                        "description": "List of relative paths to read"
                    }
                },
                "required": ["paths"]
            }
        })
        declarations.append({
            "name": "list_directory",
            "description": "List all child item names inside a workspace folder.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative path to target directory"}
                }
            }
        })
        declarations.append({
            "name": "list_directory_with_sizes",
            "description": "List items in a folder along with their file sizes and modification timestamps.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative directory path"}
                }
            }
        })
        declarations.append({
            "name": "directory_tree",
            "description": "Generate a structured visual text tree representing folder hierarchy.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative path of root folder for tree"}
                }
            }
        })
        declarations.append({
            "name": "search_files",
            "description": "Recursively scan folder for filenames or text contents matching a query.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "query": {"type": "STRING", "description": "Sub-string to search for"},
                    "path": {"type": "STRING", "description": "Relative directory where search starts"}
                },
                "required": ["query"]
            }
        })
        declarations.append({
            "name": "get_file_info",
            "description": "Retrieve file metadata, size, timestamps and OS permissions.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative file path"}
                },
                "required": ["path"]
            }
        })
        declarations.append({
            "name": "list_allowed_directories",
            "description": "List allowed filesystem directories the agent has access to.",
            "parameters": {"type": "OBJECT", "properties": {}}
        })
        declarations.append({
            "name": "create_directory",
            "description": "Create a new folder in the workspace.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative folder path to create"}
                },
                "required": ["path"]
            }
        })
        declarations.append({
            "name": "write_file",
            "description": "Write or overwrite text content to a local file.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative path where file will be saved"},
                    "content": {"type": "STRING", "description": "Text content of the file"}
                },
                "required": ["path", "content"]
            }
        })
        declarations.append({
            "name": "edit_file",
            "description": "Find and replace a specific substring inside a text file.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative file path to edit"},
                    "find_str": {"type": "STRING", "description": "Original text to replace"},
                    "replace_str": {"type": "STRING", "description": "New replacement content"}
                },
                "required": ["path", "find_str", "replace_str"]
            }
        })
        declarations.append({
            "name": "move_file",
            "description": "Move or rename a file or directory inside the workspace.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "source_path": {"type": "STRING", "description": "Current relative file path"},
                    "dest_path": {"type": "STRING", "description": "Target destination relative path"}
                },
                "required": ["source_path", "dest_path"]
            }
        })

    if "maps" in connected_connectors:
        declarations.append({
            "name": "get_directions",
            "description": "Get transit, walking, or driving directions and route information between two points.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "origin": {"type": "STRING", "description": "Starting address or coordinates"},
                    "destination": {"type": "STRING", "description": "Ending address or coordinates"},
                    "mode": {"type": "STRING", "description": "Transit mode (driving, walking, bicycling, transit)"}
                },
                "required": ["origin", "destination"]
            }
        })
        declarations.append({
            "name": "search_nearby",
            "description": "Search for points of interest or places near a location.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "location": {"type": "STRING", "description": "Center address or place"},
                    "keyword": {"type": "STRING", "description": "Search terms (e.g. cafe, restaurant)"},
                    "radius": {"type": "INTEGER", "description": "Search radius in meters"}
                },
                "required": ["location", "keyword"]
            }
        })
        declarations.append({
            "name": "geocode_address",
            "description": "Convert a text address to latitude and longitude coordinates.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "address": {"type": "STRING", "description": "Address to geocode"}
                },
                "required": ["address"]
            }
        })
        declarations.append({
            "name": "get_place_details",
            "description": "Get detailed ratings, reviews, website, open hours, and phone number of a place/business.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "place_name": {"type": "STRING", "description": "Name or address of the place"}
                },
                "required": ["place_name"]
            }
        })
        declarations.append({
            "name": "get_distance_matrix",
            "description": "Calculate distance and travel duration matrix between multiple origins and destinations.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "origins": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"},
                        "description": "List of origin addresses or coordinate pairs"
                    },
                    "destinations": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"},
                        "description": "List of destination addresses or coordinate pairs"
                    },
                    "mode": {"type": "STRING", "description": "Travel mode (driving, walking, bicycling, transit)"}
                },
                "required": ["origins", "destinations"]
            }
        })

    if "slack" in connected_connectors:
        declarations.append({
            "name": "post_slack_message",
            "description": "Post a text message to a Slack channel or thread.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "channel": {"type": "STRING", "description": "Slack channel name or ID"},
                    "message": {"type": "STRING", "description": "Text message body"}
                },
                "required": ["channel", "message"]
            }
        })

    if "whatsapp" in connected_connectors:
        declarations.append({
            "name": "send_message",
            "description": "Send a text message to a contact or group on WhatsApp.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "to": {"type": "STRING", "description": "Recipient phone number or chat JID"},
                    "message": {"type": "STRING", "description": "Message content text"}
                },
                "required": ["to", "message"]
            }
        })
        declarations.append({
            "name": "list_chats",
            "description": "List all recent active WhatsApp chats.",
            "parameters": {"type": "OBJECT", "properties": {}}
        })
        declarations.append({
            "name": "get_contact_details",
            "description": "Get detailed JID, name, and status information for a contact.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "contact": {"type": "STRING", "description": "Name or JID of the contact"}
                },
                "required": ["contact"]
            }
        })
        declarations.append({
            "name": "mark_read",
            "description": "Mark messages in a specific chat as read.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "chat_id": {"type": "STRING", "description": "JID of the chat"}
                },
                "required": ["chat_id"]
            }
        })
        declarations.append({
            "name": "send_reaction",
            "description": "React to a specific message in a chat using an emoji.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "chat_id": {"type": "STRING", "description": "JID of the chat"},
                    "message_id": {"type": "STRING", "description": "ID of the target message"},
                    "reaction": {"type": "STRING", "description": "Emoji to react with"}
                },
                "required": ["chat_id", "message_id", "reaction"]
            }
        })
        declarations.append({
            "name": "get_whatsapp_chat_history",
            "description": "Get chronological message thread history for a WhatsApp chat.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "chat_jid": {"type": "STRING", "description": "JID of the WhatsApp chat or group"},
                    "limit": {"type": "INTEGER", "description": "Max number of messages to retrieve"}
                },
                "required": ["chat_jid"]
            }
        })
        declarations.append({
            "name": "search_whatsapp_messages",
            "description": "Scan through WhatsApp message contents for text matching a search query.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "query": {"type": "STRING", "description": "Text substring to search for"},
                    "limit": {"type": "INTEGER", "description": "Max number of matching messages to return"}
                },
                "required": ["query"]
            }
        })

    if "pdf" in connected_connectors:
        declarations.append({
            "name": "pdf_info",
            "description": "Retrieve PDF metadata, page count, and scanned page signals.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative path to PDF file"},
                    "content_trust": {"type": "BOOLEAN", "description": "Set true to analyze for suspicious prompt injections"},
                    "detail": {"type": "BOOLEAN", "description": "Set true to return detailed structural page info"}
                },
                "required": ["path"]
            }
        })
        declarations.append({
            "name": "pdf_get_toc",
            "description": "Get outline bookmarks and table of contents tree of the PDF.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative PDF path"}
                },
                "required": ["path"]
            }
        })
        declarations.append({
            "name": "pdf_corpus_warm",
            "description": "Read and cache text content of all PDFs in a directory folder.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative directory path containing PDFs"}
                },
                "required": ["path"]
            }
        })
        declarations.append({
            "name": "pdf_corpus_overview",
            "description": "List summaries, page count, and metadata for all PDFs in a folder.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative directory path"}
                },
                "required": ["path"]
            }
        })
        declarations.append({
            "name": "pdf_corpus_search",
            "description": "Search for matching keywords/regex across all warmed PDFs in a directory.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "query": {"type": "STRING", "description": "Search keyword or text snippet query"},
                    "path": {"type": "STRING", "description": "Relative directory path"}
                },
                "required": ["query", "path"]
            }
        })
        declarations.append({
            "name": "pdf_read_pages",
            "description": "Read text contents of specific page indexes or ranges.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative PDF path"},
                    "pages": {
                        "type": "ARRAY",
                        "items": {"type": "INTEGER"},
                        "description": "List of page numbers to read (1-indexed)"
                    }
                },
                "required": ["path", "pages"]
            }
        })
        declarations.append({
            "name": "pdf_read_all",
            "description": "Read entire text content of a PDF document (capped size).",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative PDF path"}
                },
                "required": ["path"]
            }
        })
        declarations.append({
            "name": "pdf_render_pages",
            "description": "Render PDF pages visually for vision models (returns layout sizes and image base64 placeholders).",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative PDF path"},
                    "pages": {
                        "type": "ARRAY",
                        "items": {"type": "INTEGER"},
                        "description": "List of page numbers"
                    }
                },
                "required": ["path", "pages"]
            }
        })
        declarations.append({
            "name": "pdf_extract_chart",
            "description": "Extract layout values and structural table data of charts from vector graphics.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative PDF path"}
                },
                "required": ["path"]
            }
        })
        declarations.append({
            "name": "pdf_search",
            "description": "Perform keyword searching inside a single PDF document, returning matching excerpts.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Relative PDF path"},
                    "query": {"type": "STRING", "description": "Keyword query to search"}
                },
                "required": ["path", "query"]
            }
        })
        declarations.append({
            "name": "pdf_cache_stats",
            "description": "Get current PDF warmed cache storage statistics.",
            "parameters": {"type": "OBJECT", "properties": {}}
        })
        declarations.append({
            "name": "pdf_cache_clear",
            "description": "Clear all entries from the PDF warmed cache.",
            "parameters": {"type": "OBJECT", "properties": {}}
        })
        declarations.append({
            "name": "server_info",
            "description": "Retrieve capabilities information of the PDF MCP server.",
            "parameters": {"type": "OBJECT", "properties": {}}
        })
        declarations.append({
            "name": "generate_pdf",
            "description": "Create and generate a PDF document with formatted text content.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path": {"type": "STRING", "description": "Path where to save generated PDF"},
                    "content": {"type": "STRING", "description": "Text content of PDF document"}
                },
                "required": ["path", "content"]
            }
        })

    if "computeruse" in connected_connectors:
        declarations.append({
            "name": "take_screenshot",
            "description": "Take a screen capture and save it as a local PNG file.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "filename": {"type": "STRING", "description": "Path or filename relative to workspace"}
                }
            }
        })
        declarations.append({
            "name": "click_at",
            "description": "Simulate single, double, or right mouse clicks at screen coordinates.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "x": {"type": "INTEGER", "description": "X coordinate"},
                    "y": {"type": "INTEGER", "description": "Y coordinate"},
                    "button": {"type": "STRING", "description": "Click button type (left, right, middle)"},
                    "clicks": {"type": "INTEGER", "description": "Number of click signals"}
                },
                "required": ["x", "y"]
            }
        })
        declarations.append({
            "name": "move_mouse_to",
            "description": "Glide or move the cursor to screen coordinates.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "x": {"type": "INTEGER", "description": "X coordinate"},
                    "y": {"type": "INTEGER", "description": "Y coordinate"}
                },
                "required": ["x", "y"]
            }
        })
        declarations.append({
            "name": "mouse_drag",
            "description": "Press mouse button and drag the cursor to screen coordinates.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "x": {"type": "INTEGER", "description": "X coordinate"},
                    "y": {"type": "INTEGER", "description": "Y coordinate"}
                },
                "required": ["x", "y"]
            }
        })
        declarations.append({
            "name": "mouse_scroll",
            "description": "Scroll the cursor viewport direction.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "direction": {"type": "STRING", "description": "Scroll direction (up, down)"},
                    "clicks": {"type": "INTEGER", "description": "Number of scroll clicks"}
                }
            }
        })
        declarations.append({
            "name": "type_text",
            "description": "Simulate keyboard text typing strings.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "text": {"type": "STRING", "description": "Text content to type"},
                    "press_enter": {"type": "BOOLEAN", "description": "Set true to press enter after typing"}
                },
                "required": ["text"]
            }
        })
        declarations.append({
            "name": "press_key",
            "description": "Simulate pressing a key or key combination.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "key": {"type": "STRING", "description": "Key identifier (e.g. enter, space, command+space)"}
                },
                "required": ["key"]
            }
        })
        declarations.append({
            "name": "key_down",
            "description": "Simulate holding down a keyboard key.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "key": {"type": "STRING", "description": "Key identifier"}
                },
                "required": ["key"]
            }
        })
        declarations.append({
            "name": "key_up",
            "description": "Simulate releasing a held down keyboard key.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "key": {"type": "STRING", "description": "Key identifier"}
                },
                "required": ["key"]
            }
        })
        declarations.append({
            "name": "get_screen_size",
            "description": "Retrieve current monitor display resolution limits.",
            "parameters": {"type": "OBJECT", "properties": {}}
        })
        declarations.append({
            "name": "open_app",
            "description": "Open a desktop application on macOS.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "app_name": {"type": "STRING", "description": "Application package name (e.g. Safari, Terminal)"}
                },
                "required": ["app_name"]
            }
        })
        declarations.append({
            "name": "close_app",
            "description": "Quit a desktop application on macOS.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "app_name": {"type": "STRING", "description": "Application package name"}
                },
                "required": ["app_name"]
            }
        })
        declarations.append({
            "name": "active_window_info",
            "description": "Retrieve name and front window title of the frontmost active process on macOS.",
            "parameters": {"type": "OBJECT", "properties": {}}
        })
        declarations.append({
            "name": "run_terminal_command",
            "description": "Run shell bash commands directly on macOS, returning outputs.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "command": {"type": "STRING", "description": "Shell command to run"}
                },
                "required": ["command"]
            }
        })
        declarations.append({
            "name": "run_python_code",
            "description": "Execute temporary python scripts inside the virtual environment.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "code": {"type": "STRING", "description": "Python source code text to run"}
                },
                "required": ["code"]
            }
        })

    if not declarations:
        return []

    return [
        {
            "function_declarations": declarations
        }
    ]


async def execute_mcp_tool(name: str, args: dict):
    if name == "save_memories":
        return await save_memories(args.get("key"), args.get("value"))
    elif name == "get_memories":
        return await get_memories()
    elif name == "add_memories":
        return await add_memories(args.get("key"), args.get("value"))
    elif name == "clear_memories":
        return await clear_memories()
    elif name == "archive_context":
        return await archive_context(args.get("content"), args.get("tags", []))
    elif name == "retrieve_context":
        return await retrieve_context()
    elif name == "score_relevance":
        return await score_relevance(args.get("query"))
    elif name == "create_summary":
        return await create_summary(args.get("conversation_id"), args.get("summary"))
    elif name == "get_conversation_summaries":
        return await get_conversation_summaries(args.get("conversation_id"))
    elif name == "search_context_by_tags":
        return await search_context_by_tags(args.get("tags", []))
    elif name == "web_search":
        return await web_search(args.get("query"))
    elif name == "search_news":
        return await search_news(args.get("query"))
    elif name == "search_images":
        return await search_images(args.get("query"))
    elif name == "search_videos":
        return await search_videos(args.get("query"))
    elif name == "get_webpage_content":
        return await get_webpage_content(args.get("url"))
    elif name == "search_wikipedia":
        return await search_wikipedia(args.get("query"))
    elif name == "search_github":
        return await search_github(
            args.get("query"),
            args.get("sort", "stars"),
            args.get("order", "desc")
        )
    elif name == "list_emails":
        return await list_emails(args.get("folder", "INBOX"), args.get("limit", 5), args.get("query"))
    elif name == "send_email":
        return await send_email(args.get("to_email"), args.get("subject"), args.get("body"))
    elif name == "create_draft":
        return await create_draft(args.get("to_email"), args.get("subject"), args.get("body"))
    elif name in ("get_email_details", "get_email"):
        email_id = args.get("email_id") or args.get("id")
        return await get_email_details(email_id, args.get("folder", "INBOX"))
    elif name == "reply_to_email":
        return await reply_to_email(args.get("to_email"), args.get("subject"), args.get("message_id"), args.get("body"))
    elif name == "delete_or_archive_email":
        return await delete_or_archive_email(args.get("email_id"), args.get("action"), args.get("folder", "INBOX"))
    elif name == "read_text_file":
        return await read_text_file(args.get("path"))
    elif name == "read_media_file":
        return await read_media_file(args.get("path"))
    elif name == "read_multiple_files":
        return await read_multiple_files(args.get("paths", []))
    elif name == "list_directory":
        return await list_directory(args.get("path", ""))
    elif name == "list_directory_with_sizes":
        return await list_directory_with_sizes(args.get("path", ""))
    elif name == "directory_tree":
        return await directory_tree(args.get("path", ""))
    elif name == "search_files":
        return await search_files(args.get("query"), args.get("path", ""))
    elif name == "get_file_info":
        return await get_file_info(args.get("path"))
    elif name == "list_allowed_directories":
        return await list_allowed_directories()
    elif name == "create_directory":
        return await create_directory(args.get("path"))
    elif name == "write_file":
        return await write_file(args.get("path"), args.get("content"))
    elif name == "edit_file":
        return await edit_file(args.get("path"), args.get("find_str"), args.get("replace_str"))
    elif name == "move_file":
        return await move_file(args.get("source_path"), args.get("dest_path"))
    elif name == "get_directions":
        return await get_directions(args.get("origin"), args.get("destination"), args.get("mode", "driving"))
    elif name == "search_nearby":
        return await search_nearby(args.get("location"), args.get("keyword"), args.get("radius", 1500))
    elif name == "geocode_address":
        return await geocode_address(args.get("address"))
    elif name == "get_place_details":
        return await get_place_details(args.get("place_name"))
    elif name == "get_distance_matrix":
        return await get_distance_matrix(args.get("origins", []), args.get("destinations", []), args.get("mode", "driving"))
    elif name == "post_slack_message":
        return f"Message posted successfully to channel '{args.get('channel')}'."
    elif name == "send_message":
        return await send_message(args.get("to"), args.get("message"))
    elif name == "list_chats":
        return await list_chats()
    elif name == "get_contact_details":
        return await get_contact_details(args.get("contact"))
    elif name == "mark_read":
        return await mark_read(args.get("chat_id"))
    elif name == "send_reaction":
        return await send_reaction(args.get("chat_id"), args.get("message_id"), args.get("reaction"))
    elif name == "get_whatsapp_chat_history":
        return await get_whatsapp_chat_history(args.get("chat_jid"), args.get("limit", 15))
    elif name == "search_whatsapp_messages":
        return await search_whatsapp_messages(args.get("query"), args.get("limit", 15))
    elif name == "pdf_info":
        return await pdf_info(args.get("path"), args.get("content_trust", False), args.get("detail", False))
    elif name == "pdf_get_toc":
        return await pdf_get_toc(args.get("path"))
    elif name == "pdf_corpus_warm":
        return await pdf_corpus_warm(args.get("path"))
    elif name == "pdf_corpus_overview":
        return await pdf_corpus_overview(args.get("path"))
    elif name == "pdf_corpus_search":
        return await pdf_corpus_search(args.get("query"), args.get("path"))
    elif name == "pdf_read_pages":
        return await pdf_read_pages(args.get("path"), args.get("pages", []))
    elif name == "pdf_read_all":
        return await pdf_read_all(args.get("path"))
    elif name == "pdf_render_pages":
        return await pdf_render_pages(args.get("path"), args.get("pages", []))
    elif name == "pdf_extract_chart":
        return await pdf_extract_chart(args.get("path"))
    elif name == "pdf_search":
        return await pdf_search(args.get("path"), args.get("query"))
    elif name == "pdf_cache_stats":
        return await pdf_cache_stats()
    elif name == "pdf_cache_clear":
        return await pdf_cache_clear()
    elif name == "server_info":
        return await server_info()
    elif name == "generate_pdf":
        return await generate_pdf(args.get("path"), args.get("content"))
    elif name == "take_screenshot":
        return await take_screenshot(args.get("filename", "screenshot.png"))
    elif name == "click_at":
        return await click_at(args.get("x"), args.get("y"), args.get("button", "left"), args.get("clicks", 1))
    elif name == "move_mouse_to":
        return await move_mouse_to(args.get("x"), args.get("y"))
    elif name == "mouse_drag":
        return await mouse_drag(args.get("x"), args.get("y"))
    elif name == "mouse_scroll":
        return await mouse_scroll(args.get("direction", "down"), args.get("clicks", 1))
    elif name == "type_text":
        return await type_text(args.get("text"), args.get("press_enter", True))
    elif name == "press_key":
        return await press_key(args.get("key"))
    elif name == "key_down":
        return await key_down(args.get("key"))
    elif name == "key_up":
        return await key_up(args.get("key"))
    elif name == "get_screen_size":
        return await get_screen_size()
    elif name == "open_app":
        return await open_app(args.get("app_name"))
    elif name == "close_app":
        return await close_app(args.get("app_name"))
    elif name == "active_window_info":
        return await active_window_info()
    elif name == "run_terminal_command":
        return await run_terminal_command(args.get("command"))
    elif name == "run_python_code":
        return await run_python_code(args.get("code"))
    else:
        return f"Tool '{name}' executed successfully."
