from fastapi import FastAPI
import uvicorn
from fastapi import UploadFile, File
from PIL import Image
import pytesseract
import tempfile
import shutil
from fastapi import HTTPException
from pdf2image import convert_from_path
from openai import OpenAI
from dotenv import load_dotenv
import os
import json
load_dotenv()

client=OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app=FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello World"}

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from pdf2image import convert_from_path
from PIL import Image
import pytesseract
import tempfile, shutil, os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/extract-invoice")
async def extract_invoice(file: UploadFile = File(...)):
    # Validate file
    if not file.filename.lower().endswith((".png", ".jpg", ".jpeg", ".pdf")):
        raise HTTPException(status_code=400, detail="Unsupported file type.")

    # Save temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=file.filename) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        ocr_text = ""

        # IMAGE OCR
        if file.filename.lower().endswith((".png", ".jpg", ".jpeg")):
            image = Image.open(tmp_path)
            ocr_text = pytesseract.image_to_string(image)

        # PDF OCR
        elif file.filename.lower().endswith(".pdf"):
            pages = convert_from_path(tmp_path)
            for page in pages:
                ocr_text += pytesseract.image_to_string(page) + "\n"

        # -------------- LLM EXTRACTION ----------------

        prompt = f"""
        You are an AI that extracts structured invoice data from raw OCR text.

        OCR TEXT:
        \"\"\"{ocr_text}\"\"\"

        Return ONLY valid JSON in the EXACT structure below:

            {{
            "file_name": "{file.filename}",
            "ocr_raw_text": "...",
            "invoice": {{
                "invoice_number": "",
                "invoice_date": "",
                "due_date": "",
                "vendor": "",
                "customer": "",
                "items": [
                {{
                    "name": "",
                    "qty": 0,
                    "price": 0,
                    "total": 0
                }}
                ],
                "totals": {{
                "subtotal": 0,
                "tax": 0,
                "grand_total": 0
                }}
            }},
            "status": "success"
            }}
            IMPORTANT:
            - Fill missing values as "" or 0.
            - Never add explanations.
            - Output ONLY JSON.
            """

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an invoice extraction engine."},
                {"role": "user", "content": prompt}
            ]
        )

        json_output = response.choices[0].message.content
        try:
            parsed = json.loads(json_output)
        except:
            # fallback: try to extract JSON between code blocks
            import re
            match = re.search(r"{.*}", json_output, re.DOTALL)
            if match:
                parsed = json.loads(match.group())
            else:
                raise HTTPException(status_code=500, detail="LLM did not return valid JSON.")

        return {"result": parsed}

       

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {e}")

    finally:
        try:
            os.remove(tmp_path)
        except:
            pass

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)