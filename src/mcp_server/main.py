import logging
import os
from fastapi import FastAPI
from mcp.server.fastmcp import FastMCP

from src.mcp_server.auth import get_credentials
from src.mcp_server.confirmation import request_confirmation
from src.mcp_server.tools.docs_tool import append_to_doc
from src.mcp_server.tools.gmail_tool import send_email

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = FastMCP("Google Delivery Server")

@mcp.tool()
def append_report_to_doc(document_id: str, week_heading: str, report_content: str) -> str:
    """
    Appends a new dated section to the target Google Doc.
    Requires manual confirmation before execution.
    """
    action_desc = f"Append section '{week_heading}' to Google Doc ({document_id})"
    if not request_confirmation(action_desc):
        return "Action cancelled by user."
        
    creds = get_credentials()
    return append_to_doc(creds, document_id, week_heading, report_content)

@mcp.tool()
def notify_stakeholders(recipient: str, subject: str, html_content: str) -> str:
    """
    Sends an email to stakeholders via Gmail with the weekly report.
    Requires manual confirmation before execution.
    """
    action_desc = f"Send email to '{recipient}' with subject '{subject}'"
    if not request_confirmation(action_desc):
        return "Action cancelled by user."
        
    creds = get_credentials()
    return send_email(creds, recipient, subject, html_content)

# Optional: expose as FastAPI app if needed for SSE
app = FastAPI()

# FastMCP handles SSE mounting automatically when run with FastMCP.run()
# or we can just use the CLI to run it.

if __name__ == "__main__":
    # Ensure credentials exist before running
    if not os.path.exists("credentials.json"):
        logger.warning("credentials.json not found. Some tools may fail.")
        
    logger.info("Starting Google Delivery MCP Server...")
    # Run the server over stdio by default, or you can configure it for SSE
    mcp.run()
