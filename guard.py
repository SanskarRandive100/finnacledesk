"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern matches E followed by exactly 3 digits, case-insensitive, with word boundaries
STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    # Normalize to uppercase for comparison
    normalized_ids = [id.upper() for id in found_ids]
    
    # Check if any ID doesn't match the asker's ID
    for staff_id in normalized_ids:
        if staff_id != asker_id.upper():
            return {
                "title": "Access denied",
                "reason": "You can only view your own expense claims and information."
            }
    
    # No IDs found, or all IDs match the asker's own
    return None
