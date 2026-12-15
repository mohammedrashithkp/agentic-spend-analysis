from langchain_ollama import ChatOllama
from langchain_core.messages import ToolMessage
from langchain_core.tools import tool

@tool
def add(a: int, b:int) -> int:
    """Add two integers,"""
    return a + b

llm = ChatOllama(model="qwen2.5:3b",temperature=0)
llm_with_tools = llm.bind_tools([add])


# model proposes a tool call
messages = [("human","What is 2 plus 3? Use the add tool.")]
resp = llm_with_tools.invoke(messages)
print("PROPOSED:",resp.tool_calls)

# execute the tool
tool_call = resp.tool_calls[0]
result = add.invoke(tool_call["args"])
print("EXECUTED RESULT:", result)


#feed the result back to model
messages.append(resp)
messages.append(ToolMessage(content=str(result),tool_call_id = tool_call["id"]))
final = llm_with_tools.invoke(messages)
print("FINAL ANSWER:",repr(final.content))