## Smart OCR LLM Engine

![Smart OCR LLM Engine Thumbnail](thumbnail.png)

### Overview

**Smart OCR LLM Engine** is a FastAPI-based microservice that:
- **Accepts** invoice files as uploads (`.png`, `.jpg`, `.jpeg`, `.pdf`)
- **Performs OCR** using `pytesseract` (and `pdf2image` for PDFs)
- **Passes extracted text** to an OpenAI model
- **Returns structured JSON** containing invoice metadata, line items, and totals

This is useful for automating invoice processing, data entry, and financial workflows.

### Where this project can be used

This project is ideal anywhere you need to turn invoice files into structured data automatically, for example:

- **Accounting and bookkeeping systems**: auto-extract invoice data into your accounting software or ERP.
- **Expense management tools**: let users upload invoices/receipts and store clean JSON instead of manual entry.
- **Back-office automation**: batch process vendor/customer invoices and feed the results into databases or workflows.
- **APIs and integrations**: use this service as a backend microservice behind web apps, internal tools, or RPA flows.

### Tech Stack

- **Backend**: `FastAPI`
- **OCR**: `pytesseract`, `Pillow`, `pdf2image`
- **LLM**: `openai` (Chat Completions API, `gpt-4o-mini`)
- **Server**: `uvicorn`

### Requirements

- **Python**: >= 3.11
- **System dependencies**:
  - Tesseract OCR installed and available on the system path
  - For PDFs: poppler utilities (for `pdf2image`) installed and available
- **Environment variable**:
  - `OPENAI_API_KEY` – your OpenAI API key

### Installation

```bash
# From the project root
pip install uv

# Install Python dependencies from pyproject.toml / uv.lock
uv sync
```

Make sure Tesseract and (optionally) poppler are installed on your OS (e.g., via `brew install tesseract poppler` on macOS).

### Running the API

```bash
export OPENAI_API_KEY="your-openai-api-key"
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The service will be available at `http://localhost:8000`.

### API Reference

#### `POST /extract-invoice`

- **Description**: Upload an invoice image or PDF and receive structured invoice data as JSON.
- **Accepted file types**: `.png`, `.jpg`, `.jpeg`, `.pdf`
- **Request (multipart/form-data)**:
  - **field name**: `file`
  - **type**: `UploadFile`

**Example request using `curl`:**

```bash
curl -X POST "http://localhost:8000/extract-invoice" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/your/invoice.pdf"
```

**Successful Response (200)**:

- Returns a JSON object:
  - `result.file_name`
  - `result.ocr_raw_text`
  - `result.invoice` (with `invoice_number`, `invoice_date`, `vendor`, `customer`, `items`, `totals`)
  - `result.status`

### Sample PDF and JSON Output

There is a sample invoice PDF included in the project root:

- **Sample PDF**: `79-Asad.pdf` – a real invoice used for testing.

You can open this PDF to visually inspect the invoice and then compare it with the JSON response shown below.

### Sample JSON Output (from `response.json`)

Below is a real sample response stored in `response.json`:

```json
{
  "result": {
    "file_name": "79-Asad.pdf",
    "ocr_raw_text": "POWERPLUS\n\nGENERATORS\n\nCOMPANY DETAILS\n\nCompany Name: Power Plus®\nAddress: Plot No 44 Block 9 Clifton\nnear gizri, Karachi\n\nPhone No: 0324-2586315\n\nEmail: info@powerplusgenerators.com.pk\n\nS.no Product Description\n1 6020 China\n2 S6700H\n\nPrint date 2025-07-12\n\nInvoice no: 79\nDate: 2025-07-12\n\nINVOICE TO:\n\nAsad Shah\n\nCustomer Id : 2\n\nAdress: Peshawar\n\nPhone No: 03329202976\n\nProduct code\n4\n19\n\nEmail:\n\nQTY _Unit Price Amount\n3.00 22000.00 66000.00\n2.00 9000.00 18000.00\n\nTotal Amount: 84000.00\nAmount Paid: 0.00\nRemaining Amount: 84000.00\n\nTHANK YOU FOR YOUR BUSINESS\nIf you have questions about this Invoice, Contact: Abdul Basit at 03242586315 or info@powerplusgenerators.com.pk\n",
    "invoice": {
      "invoice_number": "79",
      "invoice_date": "2025-07-12",
      "due_date": "",
      "vendor": "Power Plus®",
      "customer": "Asad Shah",
      "items": [
        {
          "name": "6020 China",
          "qty": 3,
          "price": 22000,
          "total": 66000
        },
        {
          "name": "S6700H",
          "qty": 2,
          "price": 9000,
          "total": 18000
        }
      ],
      "totals": {
        "subtotal": 84000,
        "tax": 0,
        "grand_total": 84000
      }
    },
    "status": "success"
  }
}
```

