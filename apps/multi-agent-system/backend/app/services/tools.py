from pathlib import Path


def web_search_tool(query: str) -> str:
    # Swap with Tavily/Serp API in production.
    return f"Search insights for '{query}': market signals, benchmarks, and references."


def read_file_tool(path: str) -> str:
    file_path = Path(path)
    if not file_path.exists():
        return f"File not found: {path}"
    return file_path.read_text(encoding="utf-8")[:4000]


def calculator_tool(expression: str) -> str:
    safe_chars = "0123456789+-*/(). "
    if any(ch not in safe_chars for ch in expression):
        return "Invalid expression."
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception:
        return "Calculation failed."
