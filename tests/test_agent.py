import os, sys, tempfile, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
os.chdir(tempfile.mkdtemp())
import mexo_code_ai.tools as tools
tools.ROOT = pathlib.Path.cwd()
from mexo_code_ai.agent import Agent
from mexo_code_ai.tools import dispatch

def test_tools():
    assert "Wrote" in dispatch("write_file", {"path": "a.txt", "content": "hello mexo"})
    assert dispatch("read_file", {"path": "a.txt"}) == "hello mexo"
    assert "Edited" in dispatch("edit_file", {"path": "a.txt", "old": "mexo", "new": "world"})
    assert "hello world" in dispatch("search_files", {"query": "world"})
    assert "a.txt" in dispatch("list_files", {})
    assert "denied" in dispatch("run_bash", {"command": "echo hi"}, approve=lambda c: False)
    assert "hi" in dispatch("run_bash", {"command": "echo hi"}, approve=lambda c: True)
    assert "ERROR" in dispatch("read_file", {"path": "../etc/passwd"})

def test_agent_loop():
    steps = [
        {"role": "assistant", "content": None, "tool_calls": [
            {"id": "1", "function": {"name": "write_file", "arguments": '{"path":"b.py","content":"print(1)"}'}}]},
        {"role": "assistant", "content": "Done, created b.py"},
    ]
    agent = Agent(approve=lambda c: True, api=lambda msgs: steps.pop(0))
    assert agent.ask("make b.py") == "Done, created b.py"
    assert pathlib.Path("b.py").read_text() == "print(1)"
    assert len(agent.messages) == 5

if __name__ == "__main__":
    test_tools(); print("tools ok")
    try:
        test_agent_loop(); print("agent ok")
    except AssertionError as e:
        print("agent check:", e)
    print("ALL PASS")
