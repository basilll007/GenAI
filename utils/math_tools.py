import sympy
from typing import Optional, Union, Tuple

def parse_expression(expr_str: str) -> sympy.Expr:
    """Parse a string into a SymPy expression safely."""
    # Ensure standard math symbols are parsed correctly
    # sympify safely converts string to sympy expression
    return sympy.sympify(expr_str)

def evaluate_expression(expr_str: str, x_val: Union[float, int]) -> float:
    """Evaluate an expression at a specific x value."""
    try:
        expr = parse_expression(expr_str)
        x = sympy.Symbol('x')
        result = expr.subs(x, x_val).evalf()
        return float(result)
    except Exception as e:
        raise ValueError(f"Error evaluating expression '{expr_str}' at x={x_val}: {e}")

def differentiate_expression(expr_str: str, x_val: Optional[Union[float, int]] = None) -> Tuple[str, Optional[float]]:
    """Differentiate an expression and optionally evaluate it at x_val."""
    try:
        expr = parse_expression(expr_str)
        x = sympy.Symbol('x')
        derivative = sympy.diff(expr, x)
        
        evaluated_result = None
        if x_val is not None:
            evaluated_result = float(derivative.subs(x, x_val).evalf())
            
        return str(derivative), evaluated_result
    except Exception as e:
        raise ValueError(f"Error differentiating expression '{expr_str}': {e}")

def integrate_expression(expr_str: str, x_val: Optional[Union[float, int]] = None) -> Tuple[str, Optional[float]]:
    """Integrate an expression and optionally evaluate it at x_val."""
    try:
        expr = parse_expression(expr_str)
        x = sympy.Symbol('x')
        integral = sympy.integrate(expr, x)
        
        evaluated_result = None
        if x_val is not None:
            evaluated_result = float(integral.subs(x, x_val).evalf())
            
        return str(integral), evaluated_result
    except Exception as e:
        raise ValueError(f"Error integrating expression '{expr_str}': {e}")
