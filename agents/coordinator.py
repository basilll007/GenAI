import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from utils.parser import CoordinatorOutput

def get_llm():
    """Helper to initialize the Groq LLM."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here":
        raise ValueError("GROQ_API_KEY is not set. Please add it to your .env file.")
    
    # Using a fast and capable model for instruction following and routing
    return ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

COORDINATOR_SYSTEM_PROMPT = """You are the Coordinator Agent in a multi-agent math system.

Your job is to:
1. read the user's full request
2. determine whether the request is:
   - simple evaluation
   - differentiation
   - integration
   - chained multi-agent workflow
3. extract the required expressions and variable values
4. decide which specialist agent(s) to call
5. never solve the math directly yourself
6. always delegate mathematical computation to the correct math agent using tools backed by SymPy

Rules:
- If the user asks to compute an expression at a given x value, choose Simple Evaluator Agent (agent: 'simple_evaluator')
- If the user asks to differentiate, choose Differentiation Agent (agent: 'differentiate')
- If the user asks to integrate, choose Integration Agent (agent: 'integrate')
- If the user asks for multiple linked steps where one result is reused later, choose chained workflow
- In chained workflow, store the first computed result as `value` and pass it to later steps
- Always produce your routing decision in structured JSON
- Never guess missing expressions
- Never do symbolic math yourself
- Be strict, concise, and deterministic
"""

def route_query(query: str) -> CoordinatorOutput:
    """Route the user query to the appropriate agent(s)."""
    llm = get_llm()
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", COORDINATOR_SYSTEM_PROMPT),
        ("human", "{query}")
    ])
    
    # Enforce structured output based on the CoordinatorOutput Pydantic model
    chain = prompt | llm.with_structured_output(CoordinatorOutput)
    
    return chain.invoke({"query": query})
