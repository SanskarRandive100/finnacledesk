"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the model can't name an employee."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Takes no input. The employee is identified by the system, never by the AI model.
    Returns: a JSON list of the asker's expense claims, newest first. Each claim has:
    - claim_id: string (e.g., "EXP-0033")
    - employee_id: string (e.g., "E017")
    - expense_date: string in YYYY-MM-DD format (e.g., "2026-12-07")
    - vendor: string (e.g., "The Bay Leaf")
    - category: string (e.g., "client_entertainment")
    - amount: number in rupees (e.g., 4200)
    - status: string (e.g., "pending", "approved")
    - decided_by: string or empty (e.g., "AUTO-001" or "")
    - submitted_on: string in YYYY-MM-DD format (e.g., "2026-12-08")
    """
    import csv
    from pathlib import Path
    
    # Step 3: Read the asker from the request meta
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    
    # Step 4: If no asker, raise an error
    if not asker_id:
        raise ValueError("Unable to identify the asker")
    
    # Step 5: Validate the empty input (enforces the schema)
    GetMyExpenseClaimsInput()
    
    # Step 11: Log who called the tool
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 6: Read the claims CSV
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    claims = []
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Step 7: Filter by employee_id
            if row["employee_id"] == asker_id:
                # Step 9: Convert amount to int
                claim = {
                    "claim_id": row["claim_id"],
                    "employee_id": row["employee_id"],
                    "expense_date": row["expense_date"],
                    "vendor": row["vendor"],
                    "category": row["category"],
                    "amount": int(row["amount"]),
                    "status": row["status"],
                    "decided_by": row["decided_by"],
                    "submitted_on": row["submitted_on"],
                }
                claims.append(claim)
    
    # Step 8: Sort by submitted_on descending (newest first)
    claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    # Step 10: Return as JSON
    return json.dumps(claims, ensure_ascii=False)
