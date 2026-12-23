# Mexo Code AI

A terminal AI coding assistant, like Claude Code, built from scratch.
**Made by Mexo.**

It can read, write and edit files, search your project, and run commands
(only after you approve each command). It keeps chat history, so follow-up
tasks remember the context.

## Setup

You need Python 3 and one free API key (Groq, Gemini or OpenRouter).
Your key stays on your own device — it is never in the code.

### Termux (phone)
```bash
pkg install python git
git clone https://github.com/mexoceo/Mexo-Code-AI.git
cd Mexo-Code-AI
export GROQ_API_KEY=your_key_here
python3 -m mexo_code_ai
```

### PC
```bash
git clone https://github.com/mexoceo/Mexo-Code-AI.git
cd Mexo-Code-AI
export GROQ_API_KEY=your_key_here   # Windows: set GROQ_API_KEY=your_key_here
python3 -m mexo_code_ai
```

## Providers

| Provider | Key variable |
|---|---|
| Groq (fast, free) | `GROQ_API_KEY` |
| Gemini | `GEMINI_API_KEY` |
| OpenRouter | `OPENROUTER_API_KEY` |

Optional: `MEXO_PROVIDER=groq` and `MEXO_MODEL=model-name` to choose.

## Example tasks

- `make a calculator in python`
- `read main.py and fix the bug`
- `search where login is handled`
- `run the tests`

Every shell command asks for your approval first.

## Tests

```bash
python3 tests/test_agent.py
```

Made by Mexo.
