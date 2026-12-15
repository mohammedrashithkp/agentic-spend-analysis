from pydantic import BaseModel
from langchain_ollama import ChatOllama

class Brief(BaseModel):
    headline:str
    savings_estimate: float
    rationale: str

llm = ChatOllama(model="qwen2.5:3b",temperature=0)
structured = llm.with_structured_output(Brief)

result = structured.invoke(
    "Draft a brief:consolidate 3 travel suppliers,estimated savings 1.2 lakh rupees."
)
print(type(result))
print(result)