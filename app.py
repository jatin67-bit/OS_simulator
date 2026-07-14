import streamlit as st
import pandas as pd
import plotly.express as px
from scheduling import run_fcfs, run_round_robin
from memory import run_fifo, run_lru_custom
from agent import parse_user_prompt

# Set up page configurations
st.set_page_config(page_title="AI-Native OS Simulator", layout="wide", page_icon="💻")

st.title("🤖 AI-Native OS Algorithms Simulator")
st.write("Type your simulation requests in plain English. The AI Agent will extract parameters and execute the backend algorithms.")

# ==========================================
# SIDEBAR: SETUP & API KEYS
# ==========================================
with st.sidebar:
    st.header("🔑 Authentication & Config")
    api_key = st.text_input("Enter Google Gemini API Key", type="password")
    st.markdown("[Get a Free API Key here](https://aistudio.google.com/)")
    
    st.write("---")
    st.subheader("💡 Try these example prompts:")
    st.info("💡 *'Simulate processes P1, P2, P3 arriving at 0, 1, 2 with bursts 4, 3, 5 using Round Robin quantum 2'*")
    st.info("💡 *'Run FCFS on processes: A (arrival 0, burst 3), B (arrival 2, burst 6), C (arrival 4, burst 4)'*")
    st.info("💡 *'Simulate custom LRU page replacement for string 7,0,1,2,0,3,0,4 with a frame capacity of 3'*")

# ==========================================
# MAIN INTERFACE: THE NATURAL LANGUAGE INPUT
# ==========================================
user_prompt = st.text_area(
    "What would you like to simulate today?",
    placeholder="Describe your CPU processes or memory page stream here...",
    height=100
)

run_button = st.button("🚀 Parse & Run Simulation", type="primary")

# ==========================================
# EXECUTION LOGIC
# ==========================================
if run_button:
    if not api_key:
        st.error("Please enter your Gemini API Key in the sidebar to proceed.")
    elif not user_prompt:
        st.warning("Please type a simulation request first.")
    else:
        with st.spinner("🧠 AI Agent is analyzing instructions and extracting parameters..."):
            try:
                # 1. Pass raw text to our AI Agent Layer
                intent = parse_user_prompt(user_prompt, api_key)
                
                # Show the user what structural components the AI extracted
                st.success(f"🎯 AI successfully identified target algorithm: **{intent.algorithm}**")
                
                # ------------------------------------------
                # ROUTE TO: CPU SCHEDULING ALGORITHMS
                # ------------------------------------------
                if intent.algorithm in ["FCFS", "Round Robin"]:
                    if not intent.processes:
                        st.error("The AI recognized a CPU algorithm but couldn't extract any process parameters. Please clarify your process details.")
                    else:
                        # Reformat Pydantic output into clean lists of dicts for our backend functions
                        process_list = [{'id': p.id, 'arrival': p.arrival, 'burst': p.burst} for p in intent.processes]
                        
                        if intent.algorithm == "FCFS":
                            results_df, gantt_history = run_fcfs(process_list)
                        else: # Round Robin
                            q = intent.quantum if intent.quantum else 2 # Default to 2 if not stated
                            st.caption(f"No quantum specified, using default: {q}")
                            results_df, gantt_history = run_round_robin(process_list, q)
                        
                        # Display Metrics Table
                        st.subheader("📊 Simulation Results Matrix")
                        st.dataframe(results_df.style.highlight_max(axis=0, color="#fbc5c5"), use_container_width=True)
                        
                        # Calculate and display averages
                        avg_tat = results_df['Turnaround Time'].mean()
                        avg_wt = results_df['Waiting Time'].mean()
                        col1, col2 = st.columns(2)
                        col1.metric("Average Turnaround Time (TAT)", f"{avg_tat:.2f} cycles")
                        col2.metric("Average Waiting Time (WT)", f"{avg_wt:.2f} cycles")
                        
                        # Render Gantt Chart using Plotly
                        st.subheader("⏳ Execution Gantt Chart")
                        gantt_data = []
                        for pid, start, end in gantt_history:
                            gantt_data.append(dict(Process=pid, Start=start, Duration=end-start, End=end))
                        
                        gantt_df = pd.DataFrame(gantt_data)
                        fig = px.bar(
                            gantt_df, 
                            x="Duration", 
                            y="Process", 
                            base="Start", 
                            orientation="h",
                            color="Process",
                            text="Process",
                            color_discrete_sequence=px.colors.qualitative.Pastel
                        )
                        fig.update_yaxes(categoryorder="array", categoryarray=results_df['Process'].tolist()[::-1])
                        fig.update_layout(xaxis_title="CPU Cycles / Time", yaxis_title="Processes", showlegend=False)
                        st.plotly_chart(fig, use_container_width=True)

                # ------------------------------------------
                # ROUTE TO: VIRTUAL MEMORY ALGORITHMS
                # ------------------------------------------
                elif intent.algorithm in ["FIFO", "LRU"]:
                    if not intent.pages or not intent.capacity:
                        st.error("The AI recognized a Memory algorithm but missed page streams or capacity numbers. Provide them explicitly.")
                    else:
                        if intent.algorithm == "FIFO":
                            faults, hits, history, fault_history = run_fifo(intent.pages, intent.capacity)
                        else:
                            faults, hits, history, fault_history = run_lru_custom(intent.pages, intent.capacity)
                        
                        # Display Summary Cards
                        st.subheader("🧠 Memory Analytics Summary")
                        c1, c2, c3 = st.columns(3)
                        c1.metric("Total Page Faults", faults, delta=f"{faults} misses", delta_color="inverse")
                        c2.metric("Total Page Hits", hits, delta=f"{hits} hits", delta_color="normal")
                        c3.metric("Hit Ratio", f"{(hits / len(intent.pages)) * 100:.1f}%")
                        
                        # Rebuild a state visualization matrix table
                        st.subheader("🗺️ Memory Frame State Transitions")
                        matrix_data = {}
                        for step_idx, page in enumerate(intent.pages):
                            col_header = f"Step {step_idx+1}\n(Req: {page})"
                            current_frames = history[step_idx]
                            
                            # Pad empty frames with spaces to keep visualization uniform
                            padded_frames = current_frames + [""] * (intent.capacity - len(current_frames))
                            
                            # Append outcome label to visual output
                            padded_frames.append("❌ FAULT" if fault_history[step_idx] else "✅ HIT")
                            matrix_data[col_header] = padded_frames
                            
                        row_labels = [f"Frame {i+1}" for i in range(intent.capacity)] + ["Outcome"]
                        matrix_df = pd.DataFrame(matrix_data, index=row_labels)
                        st.dataframe(matrix_df, use_container_width=True)
                        
            except Exception as e:
                st.error(f"An unexpected runtime error occurred: {str(e)}")