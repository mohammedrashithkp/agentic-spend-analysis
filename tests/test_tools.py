from langchain_core.tools import tool
from langchain_ollama import ChatOllama

@tool 
def add(a:int,b:int) -> int:
    """Add two integers,"""
    return a+b

llm = ChatOllama(model="qwen2.5:3b",temperature=0)
resp = llm.bind_tools([add]).invoke("What is 2 plus 3? Use the add tool.")
print("TOOL CALLS:",resp.tool_calls)
print("CONTENT",repr(resp.content))