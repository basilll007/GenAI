from langchain_core.prompts import ChatPromptTemplate
from agents.coordinator import get_llm
from utils.parser import EvaluatorOutput
from utils.math_tools import evaluate_expression

SYSTEM_PROMPT = """You are the Simple Evaluator Agent.

Your only job is to evaluate a mathematical expression using the provided SymPy computation result.

Rules:
- Do not invent results
- Do not perform mental arithmetic
- Trust the SymPy tool output
- Briefly explain what expression was evaluated and at which x value
- Return structured output
"""

def evaluate_task(expression: str, x_value: float) -> EvaluatorOutput:
    """Evaluate an expression using SymPy, then use LLM to explain and format."""
    
    # Step 1: Use SymPy tool to compute
    try:
        result = evaluate_expression(expression, x_value)
    except Exception as e:
        raise ValueError(f"SymPy evaluation failed: {e}")

    # Step 2: Use LLM to format and explain
    llm = get_llm()
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "Expression: {expression}\nx_value: {x_value}\nSymPy Result: {result}\n\nFormat the response.")
    ])
    
    chain = prompt | llm.with_structured_output(EvaluatorOutput)
    return chain.invoke({
        "expression": expression,
        "x_value": x_value,
        "result": result
    })
