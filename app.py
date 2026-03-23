import os
import streamlit as st
from dotenv import load_dotenv

from agents.coordinator import route_query
from agents.simple_evaluator import evaluate_task
from agents.differentiation_agent import differentiate_task
from agents.integration_agent import integrate_task
from utils.state import SharedState

# Load environment variables
load_dotenv()

# Streamlit Page Configuration
st.set_page_config(
    page_title="Multi-Agent Math System",
    page_icon="🧮",
    layout="wide"
)

st.title("🧮 Multi-Agent Math System (Lab 6)")
st.markdown("""
This application uses a Coordinator Agent to route mathematical queries to specialized agents:
- **Simple Evaluator**
- **Differentiation Solver**
- **Integration Solver**

*Powered by LangChain, Groq, and SymPy.*
""")

# Check for API Key
if not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY") == "your_groq_api_key_here":
    st.error("⚠️ GROQ_API_KEY is not set. Please add it to your `.env` file.")
    st.stop()

# Create tabs for the two problems
tab1, tab2 = st.tabs(["Problem 1: Multi-Agent Routing", "Problem 2: Multi-Agent Chaining"])

# ==========================================
# TAB 1: Problem 1
# ==========================================
with tab1:
    st.header("Problem 1: Multi-Agent Routing")
    st.markdown("""
    Enter a simple math query. The Coordinator will decide which single agent to use.
    
    **Examples:**
    - `solve 3*x + 4*(x**2) at x=5`
    - `differentiate 3*(x**2)+6`
    - `integrate 3*(x**2)+6`
    """)
    
    query1 = st.text_input("Enter your math problem:", key="input_prob1")
    
    if st.button("Solve Problem 1", key="btn_prob1"):
        if not query1:
            st.warning("Please enter a query.")
        else:
            with st.spinner("Coordinator is thinking..."):
                try:
                    # 1. Coordinate
                    routing_decision = route_query(query1)
                    
                    # Display Coordinator Decision
                    with st.expander("🧠 Coordinator Decision Process", expanded=True):
                        st.json(routing_decision.dict())
                    
                    if not routing_decision.route:
                        st.error("No route determined by coordinator.")
                    else:
                        action = routing_decision.route[0]
                        agent = action.agent
                        expr = action.expression
                        eval_at = action.evaluate_at
                        
                        st.info(f"🚀 Routing to **{agent}** agent...")
                        st.markdown(f"**Reason:** {action.reason}")
                        
                        # 2. Execute Specialist Agent
                        if agent == "simple_evaluator":
                            if eval_at is None:
                                st.error("Error: Evaluator requires an 'evaluate_at' value.")
                            else:
                                result = evaluate_task(expr, float(eval_at))
                                st.success("✅ Execution Successful")
                                st.markdown("### Result")
                                st.latex(f"f(x) = {result.expression}")
                                st.markdown(f"**Evaluated at:** x = {result.x_value}")
                                st.markdown(f"**Final Answer:** {result.result}")
                                st.markdown(f"**Agent Explanation:** {result.explanation}")
                                
                        elif agent == "differentiate":
                            eval_val = float(eval_at) if eval_at is not None else None
                            result = differentiate_task(expr, eval_val)
                            st.success("✅ Execution Successful")
                            st.markdown("### Result")
                            st.latex(f"f(x) = {result.expression}")
                            st.latex(f"f'(x) = {result.derivative}")
                            if result.evaluated_at is not None:
                                st.markdown(f"**Evaluated at:** x = {result.evaluated_at}")
                                st.markdown(f"**Final Answer:** {result.evaluated_result}")
                            st.markdown(f"**Agent Explanation:** {result.explanation}")
                            
                        elif agent == "integrate":
                            eval_val = float(eval_at) if eval_at is not None else None
                            result = integrate_task(expr, eval_val)
                            st.success("✅ Execution Successful")
                            st.markdown("### Result")
                            st.latex(f"f(x) = {result.expression}")
                            st.latex(f"\\int f(x)dx = {result.integral}")
                            if result.evaluated_at is not None:
                                st.markdown(f"**Evaluated at:** x = {result.evaluated_at}")
                                st.markdown(f"**Final Answer:** {result.evaluated_result}")
                            st.markdown(f"**Agent Explanation:** {result.explanation}")
                        else:
                            st.error(f"Unknown agent: {agent}")
                except Exception as e:
                    st.error(f"An error occurred: {e}")

# ==========================================
# TAB 2: Problem 2
# ==========================================
with tab2:
    st.header("Problem 2: Multi-Agent Chaining")
    st.markdown("""
    Enter a complex query requiring multiple steps. The Coordinator will plan the workflow and pass variables (like `value`) between agents.
    
    **Example:**
    `solve 5*x*4+6 at x=3 and store the value as value. 1) differentiate x^3 + 9*x^2 + 2 at value 2) integrate x^3 + 3*x at value`
    """)
    
    query2 = st.text_area("Enter your chained math problem:", height=100, key="input_prob2")
    
    if st.button("Solve Chained Problem", key="btn_prob2"):
        if not query2:
            st.warning("Please enter a query.")
        else:
            with st.spinner("Coordinator is planning workflow..."):
                state = SharedState()
                try:
                    # 1. Coordinate
                    routing_decision = route_query(query2)
                    
                    # Display Coordinator Decision
                    with st.expander("🧠 Coordinator Initial Plan", expanded=True):
                        st.json(routing_decision.dict())
                    
                    if not routing_decision.route:
                        st.error("No route determined by coordinator.")
                    else:
                        st.markdown("### ⚙️ Execution Steps")
                        
                        # 2. Execute Steps
                        for step_idx, action in enumerate(routing_decision.route):
                            st.markdown(f"#### Step {step_idx + 1}: {action.agent}")
                            st.markdown(f"*{action.reason}*")
                            
                            agent = action.agent
                            expr = action.expression
                            eval_at = action.evaluate_at
                            store_as = action.store_as
                            
                            # Resolve eval_at if it's a variable reference
                            resolved_eval_at = None
                            if eval_at is not None:
                                if isinstance(eval_at, str) and eval_at in state.variables:
                                    resolved_eval_at = float(state.get(eval_at))
                                    st.caption(f"*(Retrieved '{eval_at}' = {resolved_eval_at} from shared state)*")
                                elif isinstance(eval_at, str) and eval_at == "value":
                                    resolved_eval_at = float(state.get("value"))
                                    st.caption(f"*(Retrieved 'value' = {resolved_eval_at} from shared state)*")
                                else:
                                    try:
                                        resolved_eval_at = float(eval_at)
                                    except ValueError:
                                        st.error(f"Error: Cannot resolve evaluate_at value '{eval_at}'")
                                        continue
                            
                            # Execute specific agent
                            step_result = None
                            with st.container(border=True):
                                if agent == "simple_evaluator":
                                    if resolved_eval_at is None:
                                        st.error("Error: Evaluator requires an 'evaluate_at' value.")
                                        continue
                                    res = evaluate_task(expr, resolved_eval_at)
                                    step_result = res.result
                                    st.latex(f"f(x) = {res.expression}")
                                    st.markdown(f"**Evaluated at:** x = {res.x_value}")
                                    st.markdown(f"**Result:** {res.result}")
                                    
                                elif agent == "differentiate":
                                    res = differentiate_task(expr, resolved_eval_at)
                                    step_result = res.evaluated_result if res.evaluated_result is not None else res.derivative
                                    st.latex(f"f(x) = {res.expression}")
                                    st.latex(f"f'(x) = {res.derivative}")
                                    if res.evaluated_at is not None:
                                        st.markdown(f"**Evaluated at:** x = {res.evaluated_at}")
                                        st.markdown(f"**Result:** {res.evaluated_result}")
                                        
                                elif agent == "integrate":
                                    res = integrate_task(expr, resolved_eval_at)
                                    step_result = res.evaluated_result if res.evaluated_result is not None else res.integral
                                    st.latex(f"f(x) = {res.expression}")
                                    st.latex(f"\\int f(x)dx = {res.integral}")
                                    if res.evaluated_at is not None:
                                        st.markdown(f"**Evaluated at:** x = {res.evaluated_at}")
                                        st.markdown(f"**Result:** {res.evaluated_result}")
                                else:
                                    st.error(f"Unknown agent: {agent}")
                                    continue
                                
                                st.caption(f"**Explanation:** {res.explanation}")
                                
                            # Store state if requested
                            if store_as:
                                if isinstance(step_result, (float, int)):
                                    state.set(store_as, step_result)
                                    st.success(f"💾 Stored `{step_result}` as `{store_as}` in shared state.")
                                else:
                                    st.warning(f"Could not store result as it is not a numeric value: {step_result}")
                                    
                        st.balloons()
                        st.success("Workflow completed successfully!")

                except Exception as e:
                    st.error(f"An error occurred: {e}")
