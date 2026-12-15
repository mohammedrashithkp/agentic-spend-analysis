from langchain_ollama import ChatOllama

llm = ChatOllama(model="qwen2.5:3b",temperature=0)

resp = llm.invoke("Reply with exactly one word: READY")
print(repr(resp.content))