import json
import re

from dotenv import load_dotenv
load_dotenv()  # reads GEMINI_API_KEY (and anything else) from a local .env file

from fastapi import FastAPI, Depends, Header, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, field_validator

from dataset_loader import load_legal_data
from search import LegalSearch
from legal_agent import generate_legal_response
import document_processor
import database
import auth

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set up the database (creates tables if they don't exist yet)
database.init_db()

# Load legal data + build the search index once at startup
data = load_legal_data()
search_engine = LegalSearch(data)

PHONE_REGEX = re.compile(r"^\+?[0-9]{7,15}$")

MAX_UPLOAD_BYTES = 15 * 1024 * 1024  # 15 MB

MIME_TYPES = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}


# ---------- Request/response models ----------

class SignupInput(BaseModel):
    email: EmailStr
    phone: str
    password: str

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v):
        if not PHONE_REGEX.match(v.strip()):
            raise ValueError("Enter a valid phone number (7-15 digits, optional leading +).")
        return v.strip()

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters long.")
        return v


class LoginInput(BaseModel):
    identifier: str  # email or phone
    password: str


class CaseInput(BaseModel):
    case: str
    language: str = "en"     # "en" or "hi"


# ---------- Auth endpoints ----------

@app.post("/signup")
def signup(input: SignupInput):
    if database.get_user_by_email(input.email):
        raise HTTPException(status_code=400, detail="An account with this email already exists.")
    if database.get_user_by_phone(input.phone):
        raise HTTPException(status_code=400, detail="An account with this phone number already exists.")

    pwd_hash, salt = auth.hash_password(input.password)
    user_id = database.create_user(input.email, input.phone, pwd_hash, salt)
    token = auth.create_token_for_user(user_id)

    return {"token": token, "email": input.email, "phone": input.phone}


@app.post("/login")
def login(input: LoginInput):
    identifier = input.identifier.strip()

    user = database.get_user_by_email(identifier) or database.get_user_by_phone(identifier)
    if not user:
        raise HTTPException(status_code=401, detail="No account found with that email or phone number.")

    if not auth.verify_password(input.password, user["salt"], user["password_hash"]):
        raise HTTPException(status_code=401, detail="Incorrect password.")

    token = auth.create_token_for_user(user["id"])
    return {"token": token, "email": user["email"], "phone": user["phone"]}


@app.post("/logout")
def logout(authorization: str = Header(None)):
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ", 1)[1].strip()
        database.delete_session(token)
    return {"status": "logged_out"}


# ---------- Case analysis (protected) ----------

def _normalize_language(language):
    return language if language in ("en", "hi") else "en"


@app.post("/analyze")
def analyze_case(input: CaseInput, user_id: int = Depends(auth.get_current_user_id)):
    language = _normalize_language(input.language)

    results = search_engine.search(input.case)
    result = generate_legal_response(input.case, results, language)

    case_type = result.get("case_type") if isinstance(result, dict) else None
    database.save_case(user_id, input.case, case_type, json.dumps(result))

    return {"result": result}


# ---------- Document analysis (protected) — the RAG document pipeline ----------

@app.post("/analyze-document")
async def analyze_document(
    file: UploadFile = File(...),
    language: str = Form("en"),
    user_id: int = Depends(auth.get_current_user_id),
):
    language = _normalize_language(language)

    file_bytes = await file.read()
    if len(file_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="File is too large (max 15 MB).")

    ext = document_processor.get_extension(file.filename)
    if ext not in document_processor.SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Supported: "
                   f"{', '.join(sorted(document_processor.SUPPORTED_EXTENSIONS))}.",
        )

    extraction_note = None

    # Let Gemini read the document directly — it can handle scanned
    # pages and images natively, without any local OCR setup.
    import gemini_client
    if not gemini_client.is_configured():
        raise HTTPException(status_code=400, detail="GEMINI_API_KEY is not configured on the server.")

    mime_type = MIME_TYPES.get(ext, "application/octet-stream")
    instructions = (
        "Read this document carefully. Extract and summarize, in plain English, "
        "the factual situation described in it that is relevant to a legal case — "
        "who is involved, what happened, when, and any other relevant details. "
        "Write this as a short case description, as if the person had typed it "
        "themselves. Do not add legal analysis, just describe the facts."
    )
    try:
        extracted_text = gemini_client.extract_document_text(file_bytes, mime_type, instructions)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Gemini couldn't process this document: {e}")

    results = search_engine.search(extracted_text)
    result = generate_legal_response(extracted_text, results, language)

    if extraction_note:
        result.setdefault("suggestions", []).insert(0, extraction_note)

    case_type = result.get("case_type") if isinstance(result, dict) else None
    case_text_label = f"[Document: {file.filename}]\n{extracted_text}"
    database.save_case(user_id, case_text_label, case_type, json.dumps(result))

    return {
        "result": result,
        "extracted_text": extracted_text,
        "filename": file.filename,
    }


# ---------- History (protected) ----------

@app.get("/history")
def get_history(user_id: int = Depends(auth.get_current_user_id)):
    rows = database.get_history_for_user(user_id)
    return {
        "history": [
            {
                "id": row["id"],
                "case_text": row["case_text"],
                "case_type": row["case_type"],
                "created_at": row["created_at"],
            }
            for row in rows
        ]
    }


@app.get("/history/{case_id}")
def get_history_item(case_id: int, user_id: int = Depends(auth.get_current_user_id)):
    row = database.get_case_by_id(case_id, user_id)
    if not row:
        raise HTTPException(status_code=404, detail="Case not found.")

    return {
        "id": row["id"],
        "case_text": row["case_text"],
        "case_type": row["case_type"],
        "created_at": row["created_at"],
        "result": json.loads(row["result_json"]),
    }
