# In normalization_api.py
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from the .env.local file in the same directory
load_dotenv('.env.local')

# --- API Setup ---
app = FastAPI(
    title="VeriGuard Normalization Guardrail API",
    description="A real-time API to normalize noisy text inputs, making downstream AI models more robust.",
    version="1.0.0"
)

# --- OpenAI Client Initialization ---
api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError("OPENAI_API_KEY environment variable not set. Please create a .env.local file.")

client = OpenAI(api_key=api_key)

# --- Data Models (for API request and response) ---
class NoisyClaim(BaseModel):
    text: str
    # Example to show in the API docs
    class Config:
        json_schema_extra = {
            "example": {
                "text": "omg biden just sign order today, cannot call ‘China virus’ liao"
            }
        }

class NormalizedClaim(BaseModel):
    original_text: str
    normalized_text: str
    model_used: str

# --- Core Logic ---
# This prompt is the "secret sauce" of this service.
NORMALIZATION_PROMPT_TEMPLATE = """
You are an AI text normalization engine. Your sole function is to take a potentially noisy, informal, or dialectal claim from social media and convert it into a clean, standardized, and grammatically correct statement. Preserve the core meaning and entities perfectly.

- Correct typos and grammatical errors.
- Expand slang, abbreviations, and informalities into formal language.
- Resolve double negatives into a clear, positive statement.

Example 1:
Noisy Claim: "Soros son sez he and dad pickd Harris 4 VP after pic interview!"
Normalized Claim: "George Soros's son said that he and his father picked Kamala Harris for Vice President after a picture interview."

Example 2:
Noisy Claim: "It is not untrue that President-elect Joe Biden’s German shepherd, Major, is set to become the first shelter dog in the White House."
Normalized Claim: "President-elect Joe Biden’s German shepherd, Major, is set to become the first shelter dog in the White House."

Example 3:
Noisy Claim: "{claim}"
Normalized Claim:
"""

def normalize_claim_with_llm(claim_text: str, model: str = "gpt-4o") -> str:
    """
    Uses a large language model to perform the normalization task.
    """
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user", 
                    "content": NORMALIZATION_PROMPT_TEMPLATE.format(claim=claim_text)
                }
            ],
            temperature=0.0, # Set to 0.0 for maximum determinism and consistency
            max_tokens=256
        )
        normalized_text = response.choices[0].message.content.strip()
        return normalized_text
    except Exception as e:
        # In a real product, you'd have more robust error logging here
        print(f"An error occurred with the OpenAI API: {e}")
        raise HTTPException(status_code=503, detail="The normalization service is currently unavailable.")

# --- API Endpoint ---
@app.post("/normalize", response_model=NormalizedClaim)
async def normalize(claim: NoisyClaim):
    """
    This endpoint receives a noisy text claim and returns its standardized, normalized version.
    It acts as a pre-processing middleware to improve the reliability of downstream AI systems.
    """
    normalized_version = normalize_claim_with_llm(claim.text)
    
    return NormalizedClaim(
        original_text=claim.text,
        normalized_text=normalized_version,
        model_used="gpt-4o"
    )