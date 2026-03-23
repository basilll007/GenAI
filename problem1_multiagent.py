import os
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from agents.coordinator import route_query
from agents.simple_evaluator import evaluate_task
from agents.differentiation_agent import differentiate_task
from agents.integration_agent import integrate_task

# Load environment variables (like GROQ_API_KEY)
load_dotenv()

console = Console()

def run_problem1():
    console.print(Panel.fit("Multi-Agent Math System - Problem 1: Routing", style="bold blue"))
    
    while True:
        query = Prompt.ask("\n[bold green]Enter a math problem (or 'q' to quit)[/bold green]")
        if query.lower() in ['q', 'quit', 'exit']:
            break
            
        console.print("\n[yellow]Coordinator is thinking...[/yellow]")
        try:
            # 1. Coordinate
            routing_decision = route_query(query)
            
            console.print(Panel(
                f"[bold cyan]Task Type:[/bold cyan] {routing_decision.task_type}\n"
                f"[bold cyan]Summary:[/bold cyan] {routing_decision.final_user_message}\n"
                f"[bold cyan]Route:[/bold cyan] {routing_decision.route}",
                title="Coordinator Decision",
                border_style="cyan"
            ))
            
            if not routing_decision.route:
                console.print("[red]No route determined by coordinator.[/red]")
                continue
                
            action = routing_decision.route[0]
            agent = action.agent
            expr = action.expression
            eval_at = action.evaluate_at
            
            console.print(f"[magenta]Routing to [bold]{agent}[/bold] agent...[/magenta]")
            
            # 2. Execute Specialist Agent
            if agent == "simple_evaluator":
                if eval_at is None:
                    console.print("[red]Error: Evaluator requires an 'evaluate_at' value.[/red]")
                    continue
                result = evaluate_task(expr, float(eval_at))
                console.print(Panel(
                    f"[bold green]Expression:[/bold green] {result.expression}\n"
                    f"[bold green]Evaluated at x =[/bold green] {result.x_value}\n"
                    f"[bold green]Result:[/bold green] {result.result}\n"
                    f"[bold green]Explanation:[/bold green] {result.explanation}",
                    title="Simple Evaluator Output",
                    border_style="green"
                ))
                
            elif agent == "differentiate":
                eval_val = float(eval_at) if eval_at is not None else None
                result = differentiate_task(expr, eval_val)
                console.print(Panel(
                    f"[bold green]Expression:[/bold green] {result.expression}\n"
                    f"[bold green]Derivative:[/bold green] {result.derivative}\n"
                    f"[bold green]Evaluated at x =[/bold green] {result.evaluated_at}\n"
                    f"[bold green]Evaluated Result:[/bold green] {result.evaluated_result}\n"
                    f"[bold green]Explanation:[/bold green] {result.explanation}",
                    title="Differentiation Agent Output",
                    border_style="green"
                ))
                
            elif agent == "integrate":
                eval_val = float(eval_at) if eval_at is not None else None
                result = integrate_task(expr, eval_val)
                console.print(Panel(
                    f"[bold green]Expression:[/bold green] {result.expression}\n"
                    f"[bold green]Integral:[/bold green] {result.integral}\n"
                    f"[bold green]Evaluated at x =[/bold green] {result.evaluated_at}\n"
                    f"[bold green]Evaluated Result:[/bold green] {result.evaluated_result}\n"
                    f"[bold green]Explanation:[/bold green] {result.explanation}",
                    title="Integration Agent Output",
                    border_style="green"
                ))
            else:
                console.print(f"[red]Unknown agent: {agent}[/red]")
                
        except Exception as e:
            console.print(f"[bold red]An error occurred:[/bold red] {e}")

if __name__ == "__main__":
    if not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY") == "your_groq_api_key_here":
        console.print("[bold red]Please set your GROQ_API_KEY in the .env file before running.[/bold red]")
    else:
        run_problem1()
