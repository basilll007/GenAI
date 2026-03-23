from typing import Optional
from langchain_core.prompts import ChatPromptTemplate
from agents.coordinator import get_llm
from utils.parser import IntegrationOutput
from utils.math_tools import integrate_expression

SYSTEM_PROMPT = """You are the Integration Agent.

Your only job is to integrate the given expression using the provided SymPy computation result.
If an evaluation point is provided, also evaluate the resulting integral expression at that x value.

Rules:
- Do not compute math yourself
- Use only the tool result
- Return both the integral expression and evaluated result if available
- Keep the explanation short and precise
- IMPORTANT: If 'evaluated_at' is 'null' (no evaluation requested), set evaluated_at to null (not the string "null") and evaluated_result to null
"""

def integrate_task(expression: str, evaluate_at: Optional[float] = None) -> IntegrationOutput:
    """Integrate using SymPy, then use LLM to explain and format."""

    # Step 1: Use SymPy tool to compute
    try:
        integral, evaluated_result = integrate_expression(expression, evaluate_at)
    except Exception as e:
        raise ValueError(f"SymPy integration failed: {e}")

    # Step 2: Use LLM to format and explain
    llm = get_llm()
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", """Expression: {expression}
Evaluate at: {evaluate_at}
Integral: {integral}
Evaluated Result: {evaluated_result}

Format the response. If Evaluate at is 'null' or 'None', then the evaluated_at field should be null (JSON null, not the string "null").
""")
    ])

    chain = prompt | llm.with_structured_output(IntegrationOutput)
    return chain.invoke({
        "expression": expression,
        "evaluate_at": evaluate_at if evaluate_at is not None else "null",
        "integral": integral,
        "evaluated_result": evaluated_result if evaluated_result is not None else "null"
    })
