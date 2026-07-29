# SmartLearn Agent

## Project
A learning assistant that answers questions from user-provided text/PDF
with source citations. Day 1 deliverable is a CLI Q&A tool.

## Tech Stack
- Python 3.12
- openai SDK (pointed at OpenRouter)
- python-dotenv

## AI Coding Environment
- Claude Code (backed by DeepSeek) drives the repo.
- Python programs call OpenRouter separately.

## Conventions
- API keys live in .env, loaded via python-dotenv, never printed or committed.
- One function per responsibility; keep changes small and reviewable.

## Do Not Modify
- .env, .gitignore
- Do not hardcode any API key in source files.
