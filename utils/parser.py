from pydantic import BaseModel, Field
from typing import List, Optional, Union

class RouteAction(BaseModel):
    agent: str = Field(description="The specialist agent to call: 'simple_evaluator', 'differentiate', or 'integrate'")
    expression: str = Field(description="The mathematical expression to process")
    evaluate_at: Optional[Union[float, int, str]] = Field(description="The numeric value to evaluate at, or 'value' if using a stored variable. Null if not needed.")
    store_as: Optional[str] = Field(description="Variable name to store the result as, e.g., 'value'. Null if not needed.")
    reason: str = Field(description="Short explanation of why this agent was chosen")

class CoordinatorOutput(BaseModel):
    task_type: str = Field(description="Type of task: 'single' or 'chained'")
    route: List[RouteAction] = Field(description="Ordered list of agents to call")
    final_user_message: str = Field(description="Short summary of what will be done")

class EvaluatorOutput(BaseModel):
    agent: str = Field(default="simple_evaluator")
    expression: str
    x_value: Union[float, int]
    result: float
    explanation: str

class DifferentiationOutput(BaseModel):
    agent: str = Field(default="differentiate")
    expression: str
    derivative: str
    evaluated_at: Optional[Union[float, int]] = None
    evaluated_result: Optional[float] = None
    explanation: str

class IntegrationOutput(BaseModel):
    agent: str = Field(default="integrate")
    expression: str
    integral: str
    evaluated_at: Optional[Union[float, int]] = None
    evaluated_result: Optional[float] = None
    explanation: str
