import os
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from agents.coordinator import route_query
from agents.simple_evaluator import evaluate_task
from agents.differentiation_agent import differentiate_task
from agents.integration_agent import integrate_task
from utils.state import SharedState

# Load environment variables (like GROQ_API_KEY)
load_dotenv()

console = Console()

def run_problem2():
    console.print(Panel.fit("Multi-Agent Math System - Problem 2: Chained Workflow", style="bold blue"))
    
    state = SharedState()
    
    while True:
        query = Prompt.ask("\n[bold green]Enter a chained math problem (or 'q' to quit)[/bold green]")
        if query.lower() in ['q', 'quit', 'exit']:
            break
            
        console.print("\n[yellow]Coordinator is planning workflow...[/yellow]")
        state.clear() # Clear state for each new query
        
        try:
            # 1. Coordinate
            routing_decision = route_query(query)
            
            console.print(Panel(
                f"[bold cyan]Task Type:[/bold cyan] {routing_decision.task_type}\n"
                f"[bold cyan]Summary:[/bold cyan] {routing_decision.final_user_message}",
                title="Coordinator Initial Plan",
                border_style="cyan"
            ))
            
            if not routing_decision.route:
                console.print("[red]No route determined by coordinator.[/red]")
                continue
                
            # 2. Execute Steps
            for step_idx, action in enumerate(routing_decision.route):
                agent = action.agent
                expr = action.expression
                eval_at = action.evaluate_at
                store_as = action.store_as
                
                console.print(f"\n[magenta]--- Step {step_idx + 1}: Routing to [bold]{agent}[/bold] agent ---[/magenta]")
                console.print(f"[dim]Reason: {action.reason}[/dim]")
                
                # Resolve eval_at if it's a variable reference
                resolved_eval_at = None
                if eval_at is not None:
                    if isinstance(eval_at, str) and eval_at in state.variables:
                        resolved_eval_at = float(state.get(eval_at))
                        console.print(f"[dim]Retrieved '{eval_at}' = {resolved_eval_at} from shared state[/dim]")
                    elif isinstance(eval_at, str) and eval_at == "value":
                        # Fallback if "value" string is literal but we need a numeric value, wait, handled above
                        resolved_eval_at = float(state.get("value"))
                        console.print(f"[dim]Retrieved 'value' = {resolved_eval_at} from shared state[/dim]")
                    else:
                        try:
                            resolved_eval_at = float(eval_at)
                        except ValueError:
                            console.print(f"[red]Error: Cannot resolve evaluate_at value '{eval_at}'[/red]")
                            continue
                
                # Execute specific agent
                step_result = None
                if agent == "simple_evaluator":
                    if resolved_eval_at is None:
                        console.print("[red]Error: Evaluator requires an 'evaluate_at' value.[/red]")
                        continue
                    res = evaluate_task(expr, resolved_eval_at)
                    step_result = res.result
                    console.print(Panel(
                        f"[bold green]Expression:[/bold green] {res.expression}\n"
                        f"[bold green]Evaluated at x =[/bold green] {res.x_value}\n"
                        f"[bold green]Result:[/bold green] {res.result}\n"
                        f"[bold green]Explanation:[/bold green] {res.explanation}",
                        title=f"Step {step_idx + 1}: Simple Evaluator Output",
                        border_style="green"
                    ))
                    
                elif agent == "differentiate":
                    res = differentiate_task(expr, resolved_eval_at)
                    step_result = res.evaluated_result if res.evaluated_result is not None else res.derivative
                    console.print(Panel(
                        f"[bold green]Expression:[/bold green] {res.expression}\n"
                        f"[bold green]Derivative:[/bold green] {res.derivative}\n"
                        f"[bold green]Evaluated at x =[/bold green] {res.evaluated_at}\n"
                        f"[bold green]Evaluated Result:[/bold green] {res.evaluated_result}\n"
                        f"[bold green]Explanation:[/bold green] {res.explanation}",
                        title=f"Step {step_idx + 1}: Differentiation Agent Output",
                        border_style="green"
                    ))
                    
                elif agent == "integrate":
                    res = integrate_task(expr, resolved_eval_at)
                    step_result = res.evaluated_result if res.evaluated_result is not None else res.integral
                    console.print(Panel(
                        f"[bold green]Expression:[/bold green] {res.expression}\n"
                        f"[bold green]Integral:[/bold green] {res.integral}\n"
                        f"[bold green]Evaluated at x =[/bold green] {res.evaluated_at}\n"
                        f"[bold green]Evaluated Result:[/bold green] {res.evaluated_result}\n"
                        f"[bold green]Explanation:[/bold green] {res.explanation}",
                        title=f"Step {step_idx + 1}: Integration Agent Output",
                        border_style="green"
                    ))
                else:
                    console.print(f"[red]Unknown agent: {agent}[/red]")
                    continue
                
                # Store state if requested
                if store_as:
                    # In case step_result is not just a float, we handle it
                    if isinstance(step_result, (float, int)):
                        state.set(store_as, step_result)
                        console.print(f"[yellow]Stored {step_result} as '{store_as}' in shared state.[/yellow]")
                    else:
                        console.print(f"[red]Could not store result as it is not a numeric value: {step_result}[/red]")

        except Exception as e:
            console.print(f"[bold red]An error occurred:[/bold red] {e}")

if __name__ == "__main__":
    if not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY") == "your_groq_api_key_here":
        console.print("[bold red]Please set your GROQ_API_KEY in the .env file before running.[/bold red]")
    else:
        run_problem2()
