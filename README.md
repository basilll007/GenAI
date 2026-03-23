# Lab 6: Multi-Agent Math Application

A complete LangChain + Groq multi-agent system that solves math problems using SymPy.

## Project Structure
- `problem1_multiagent.py`: Entry point for the simple routing system.
- `problem2_multiagent_chain.py`: Entry point for the chained workflow system.
- `agents/`: Contains the Coordinator and Specialist agents (evaluator, differentiation, integration).
- `utils/`: Contains mathematical tools (SymPy integration), state management, and parsing schemas.

## Requirements
- Python 3.9+
- A Groq API key

## Setup Instructions

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   Copy the example environment file and add your Groq API Key.
   ```bash
   cp .env.example .env
   ```
   Open `.env` and replace `your_groq_api_key_here` with your actual Groq API key.

## Running the Application

### Problem 1: Multi-Agent Routing System
Run the first problem where the coordinator decides which single agent to use:
```bash
python problem1_multiagent.py
```
**Example Inputs:**
- `"solve 3*x + 4*(x**2) at x=5"`
- `"differentiate 3*(x**2)+6"`
- `"integrate 3*(x**2)+6"`

### Problem 2: Multi-Agent Chaining System
Run the second problem where the coordinator handles chained mathematical workflows and stores intermediate values:
```bash
python problem2_multiagent_chain.py
```
**Example Input:**
- `"solve 5*x*4+6 at x=3 and store the value as value. 1) differentiate x^3 + 9*x^2 + 2 at value 2) integrate x^3 + 3*x at value"`

## Notes for Assignment Report
- The coordinator logs are formatted with `rich` panels, making them ideal for screenshots.
- The LLM delegates mathematical operations to `SymPy`, ensuring precise symbolic math without hallucination.
- Intermediate variables are seamlessly passed between steps using the `SharedState` utility.
