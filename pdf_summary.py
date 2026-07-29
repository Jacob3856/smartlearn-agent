import os
import sys
import argparse
from openai import OpenAI
from dotenv import load_dotenv
import fitz  # pymupdf

load_dotenv()

MODEL = "qwen/qwen3.5-flash-02-23"


def _page_summary(pages):
    """Return a short summary like '3 pages, 2 with text'."""
    total = len(pages)
    with_text = sum(1 for p in pages if p["text"])
    if with_text == total:
        return f"{total} page{'s' if total != 1 else ''}"
    else:
        return f"{total} page{'s' if total != 1 else ''}, {with_text} with extractable text"


def extract_text(pdf_path):
    """Extract text from a PDF file, returning a list of {page, text} dicts."""
    try:
        doc = fitz.open(pdf_path)
    except Exception:
        raise SystemExit(f"Error: Cannot open '{pdf_path}'. Is it a valid PDF file?")

    total = len(doc)
    print(f"Opening PDF: {total} page{'s' if total != 1 else ''}")

    pages = []
    for i, page in enumerate(doc, 1):
        sys.stderr.write(f"\rExtracting page {i}/{total}...")
        sys.stderr.flush()
        text = page.get_text().strip()
        pages.append({"page": i, "text": text})

    sys.stderr.write("\rExtraction complete: " + _page_summary(pages) + "\n")
    sys.stderr.flush()
    doc.close()
    return pages


def build_prompt(pages):
    """Build the LLM prompt from extracted pages."""
    numbered = []
    for p in pages:
        numbered.append(f"[Page {p['page']}]\n{p['text']}")
    full_text = "\n\n".join(numbered)

    system_prompt = """You are a precise document summarizer.

Rules:
1. Output exactly three sections with these headings: ## Overview, ## Key Points, ## Limitations.
2. Overview: 2-4 sentences summarizing what the document is about.
3. Key Points: 5-10 bullet points of the most important facts or arguments.
   - EVERY bullet point MUST end with a [Page X] citation.
   - If the point draws from multiple pages, cite all of them, e.g. [Page 2, 5].
4. Limitations: 2-4 bullet points about what the document does NOT cover,
   what context is missing, or any caveats the reader should know.
5. Write in English. Do NOT add any text outside the three sections.
6. Do NOT speculate or add information beyond what the document contains."""

    user_prompt = f"""Here is the document:

{full_text}

Please summarize according to the rules."""

    return system_prompt, user_prompt


def call_llm(system_prompt, user_prompt):
    """Send the prompt to the LLM via OpenRouter and return the response."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise SystemExit("OPENROUTER_API_KEY is missing. Add it to .env and try again.")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )

    return response.choices[0].message.content


def main():
    parser = argparse.ArgumentParser(description="PDF Summary Tool")
    parser.add_argument("pdf_path", help="Path to the PDF file to summarize")
    args = parser.parse_args()

    if not os.path.isfile(args.pdf_path):
        raise SystemExit(f"Error: File not found: '{args.pdf_path}'")

    pages = extract_text(args.pdf_path)

    if not pages:
        raise SystemExit("Error: Could not read any pages from the PDF.")

    has_text = any(p["text"] for p in pages)
    if not has_text:
        raise SystemExit(
            "This PDF contains no extractable text. "
            "It may be a scanned document or contain only images. "
            "OCR processing is not currently supported."
        )

    system_prompt, user_prompt = build_prompt(pages)

    print("Summarizing...\n")
    summary = call_llm(system_prompt, user_prompt)
    print(summary)


if __name__ == "__main__":
    main()
