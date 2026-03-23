from typing import Any, Dict

class SharedState:
    """
    A simple shared state dictionary to pass variables (like `value`) 
    between agents in a chained multi-agent workflow.
    """
    def __init__(self):
        self.variables: Dict[str, Any] = {}

    def set(self, key: str, value: Any):
        """Store a value in the shared state."""
        self.variables[key] = value

    def get(self, key: str) -> Any:
        """Retrieve a value from the shared state."""
        if key not in self.variables:
            raise KeyError(f"Variable '{key}' not found in shared state.")
        return self.variables[key]

    def clear(self):
        """Clear the shared state."""
        self.variables.clear()

    def __str__(self):
        return str(self.variables)
