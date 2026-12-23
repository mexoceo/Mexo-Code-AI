"""Mexo Code AI - terminal AI coding assistant. Made by Mexo."""
import os, json, urllib.request
from .tools import TOOL_DEFS, dispatch

PROVIDERS = {
    "groq": ("https://api.groq.com/openai/v1/chat/completions", "llama-3.3-70b-versatile", "GROQ_API_KEY"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "gemini-2.0-flash", "GEMINI_API_KEY"),
    "openrouter": ("https://openrouter.ai/api/v1/chat/completions", "meta-llama/llama-3.3-70b-instruct:free", "OPENROUTER_API_KEY"),
}
SYSTEM = ("You are Mexo Code AI, a coding assistant made by Mexo. "
          "Use tools to read, write, edit files, search, and run commands. "
          "Finish the task, then explain briefly what you did.")

def pick_provider():
    name = os.environ.get("MEXO_PROVIDER", "").lower()
    if name in PROVIDERS:
        url, model, env = PROVIDERS[name]
        return url, os.environ.get("MEXO_MODEL", model), os.environ.get(env, "")
    for name, (url, model, env) in PROVIDERS.items():
        if os.environ.get(env):
            return url, os.environ.get("MEXO_MODEL", model), os.environ[env]
    return None, None, ""

def call_api(url, model, key, messages):
    body = json.dumps({"model": model, "messages": messages, "tools": TOOL_DEFS}).encode()
    req = urllib.request.Request(url, data=body, headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + key})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["choices"][0]["message"]

class Agent:
    def __init__(self, approve=None, api=None):
        self.messages = [{"role": "system", "content": SYSTEM}]
        self.approve = approve or (lambda cmd: input(f"\nRun command? {cmd}\n[y/N] ").strip().lower() == "y")
        self.api = api  # injectable for tests

    def ask(self, prompt, max_steps=15):
        url, model, key = pick_provider()
        if not self.api and not key:
            return ("No API key found. Set one: export GROQ_API_KEY=your_key "
                    "(or GEMINI_API_KEY / OPENROUTER_API_KEY). Key stays on your device.")
        self.messages.append({"role": "user", "content": prompt})
        for _ in range(max_steps):
            msg = self.api(self.messages) if self.api else call_api(url, model, key, self.messages)
            self.messages.append(msg)
            calls = msg.get("tool_calls") or []
            if not calls:
                return msg.get("content") or ""
            for c in calls:
                fn = c["function"]; args = json.loads(fn.get("arguments") or "{}")
                print(f"  [tool] {fn['name']} {args}")
                result = dispatch(fn["name"], args, self.approve)
                self.messages.append({"role": "tool", "tool_call_id": c.get("id", "1"), "content": str(result)[:8000]})
        return "Stopped: too many steps."

def main():
    print("Mexo Code AI - Made by Mexo. Type your task, 'exit' to quit.")
    agent = Agent()
    while True:
        try:
            prompt = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if prompt.lower() in ("exit", "quit"):
            break
        if prompt:
            print("\nAI:", agent.ask(prompt))

if __name__ == "__main__":
    main()
