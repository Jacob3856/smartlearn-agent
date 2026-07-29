CLI Q&A Tool - PRD

What it does:
  A command-line tool that takes a multi-paragraph text and a question,
  then uses an LLM to answer with paragraph-level citations.

Input:
  1. Multi-line text (paste, end with a line "END") OR a file via --file
  2. One or more questions

Output:
  Answers referencing paragraphs as [Paragraph X].

Done when:
  - Answers include [Paragraph X] citations
  - Absent info returns exactly: The text does not provide this information.
  - Empty text exits with a friendly error BEFORE any API call
  - API key loaded from .env, never printed
  - python3 -m py_compile cli_qa.py succeeds
