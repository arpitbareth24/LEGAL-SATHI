import base64
import os

GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.6-flash")

_client = None


def is_configured():
    return bool(os.environ.get("GEMINI_API_KEY"))


def _get_client():
    global _client
    if _client is None:
        from google import genai
        # genai.Client() reads GEMINI_API_KEY from the environment automatically.
        _client = genai.Client()
    return _client


def generate_json(system_prompt, user_message):
    """Ask Gemini to respond with a JSON object as plain text. Returns the
    raw text (the caller is responsible for json.loads-ing it)."""
    client = _get_client()
    interaction = client.interactions.create(
        model=GEMINI_MODEL,
        system_instruction=system_prompt,
        input=user_message,
        response_format={"type": "text", "mime_type": "application/json"},
    )
    return interaction.output_text


def extract_document_text(file_bytes, mime_type, instructions):
    """Send a document/image directly to Gemini (which can read scanned
    pages and images natively, no local OCR needed) and get back plain
    text describing its contents, grounded in the given instructions."""
    client = _get_client()

    if mime_type.startswith("image/"):
        part_type = "image"
    else:
        part_type = "document"

    interaction = client.interactions.create(
        model=GEMINI_MODEL,
        input=[
            {"type": "text", "text": instructions},
            {
                "type": part_type,
                "data": base64.b64encode(file_bytes).decode("utf-8"),
                "mime_type": mime_type,
            },
        ],
    )
    return interaction.output_text
