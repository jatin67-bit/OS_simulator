import os
import streamlit as st
import pandas as pd
import plotly.express as px
from scheduling import run_fcfs, run_round_robin
from memory import run_fifo, run_lru_custom
from agent import parse_user_prompt

# Set up page configurations
st.set_page_config(
    page_title="AI-Native OS Algorithms Simulator",
    layout="wide",
    page_icon="💻",
    initial_sidebar_state="expanded"
)

st.title("🤖 AI-Native OS Algorithms Simulator")
st.caption("A dual-mode Operating System simulation suite: Natural Language driven via Google Gemini, or direct parameter input.")

# ==========================================
# SHARED VISUALIZATION HELPERS
# ==========================================
def render_cpu_results(algorithm_name: str, results_df: pd.DataFrame, gantt_history: list):
    st.subheader(f"📊 Simulation Results: {algorithm_name}")
    st.dataframe(results_df.style.highlight_max(axis=0, color="#fbc5c5"), use_container_width=True)

    avg_tat = results_df['Turnaround Time'].mean()
    avg_wt = results_df['Waiting Time'].mean()
    col1, col2 = st.columns(2)
    col1.metric("Average Turnaround Time (TAT)", f"{avg_tat:.2f} cycles")
    col2.metric("Average Waiting Time (WT)", f"{avg_wt:.2f} cycles")

    st.subheader("⏳ Execution Gantt Chart")
    gantt_data = []
    for pid, start, end in gantt_history:
        gantt_data.append(dict(Process=str(pid), Start=start, Duration=end - start, End=end))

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


def render_memory_results(algorithm_name: str, pages: list, capacity: int, faults: int, hits: int, history: list, fault_history: list):
    st.subheader(f"🧠 Memory Analytics: {algorithm_name}")
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Page Faults", faults, delta=f"{faults} misses", delta_color="inverse")
    c2.metric("Total Page Hits", hits, delta=f"{hits} hits", delta_color="normal")
    hit_ratio = (hits / len(pages)) * 100 if pages else 0
    c3.metric("Hit Ratio", f"{hit_ratio:.1f}%")

    st.subheader("🗺️ Memory Frame State Transitions")
    matrix_data = {}
    for step_idx, page in enumerate(pages):
        col_header = f"Step {step_idx+1}\n(Req: {page})"
        current_frames = history[step_idx]
        padded_frames = current_frames + [""] * (capacity - len(current_frames))
        padded_frames.append("❌ FAULT" if fault_history[step_idx] else "✅ HIT")
        matrix_data[col_header] = padded_frames

    row_labels = [f"Frame {i+1}" for i in range(capacity)] + ["Outcome"]
    matrix_df = pd.DataFrame(matrix_data, index=row_labels)
    st.dataframe(matrix_df, use_container_width=True)


# ==========================================
# SIDEBAR
# ==========================================
with st.sidebar:
    st.header("🔑 Authentication & Config")
    env_api_key = os.getenv("GEMINI_API_KEY", "")
    api_key = st.text_input(
        "Enter Google Gemini API Key",
        value=env_api_key,
        type="password",
        help="Needed only for Natural Language parsing tab. You can get one for free at Google AI Studio."
    )
    st.markdown("[Get a Free API Key here](https://aistudio.google.com/)")

    st.write("---")
    st.subheader("💡 Example AI Prompts:")
    st.info("💡 *'Simulate processes P1, P2, P3 arriving at 0, 1, 2 with bursts 4, 3, 5 using Round Robin quantum 2'*")
    st.info("💡 *'Run FCFS on processes: A (arrival 0, burst 3), B (arrival 2, burst 6), C (arrival 4, burst 4)'*")
    st.info("💡 *'Simulate custom LRU page replacement for string 7,0,1,2,0,3,0,4 with a frame capacity of 3'*")


# ==========================================
# TABS: AI AGENT VS MANUAL INPUT
# ==========================================
tab_ai, tab_manual = st.tabs(["🤖 AI Natural Language Agent", "⚙️ Manual Simulator (No API Key Required)"])

with tab_ai:
    st.markdown("### Natural Language OS Simulation")
    st.write("Describe your simulation in conversational English. Gemini will parse parameters deterministically via Pydantic schemas.")

    user_prompt = st.text_area(
        "Simulation Request:",
        placeholder="e.g. Simulate processes P1, P2, P3 arriving at 0, 1, 2 with bursts 4, 3, 5 using Round Robin quantum 2",
        height=100
    )

    if st.button("🚀 Parse & Run Simulation", type="primary", key="btn_ai"):
        if not api_key:
            st.error("Please enter your Google Gemini API Key in the sidebar (or switch to the 'Manual Simulator' tab).")
        elif not user_prompt.strip():
            st.warning("Please enter a simulation prompt.")
        else:
            with st.spinner("🧠 AI Agent is analyzing instructions and extracting parameters..."):
                try:
                    intent = parse_user_prompt(user_prompt, api_key)
                    st.success(f"🎯 Target algorithm detected: **{intent.algorithm}**")

                    if intent.algorithm in ["FCFS", "Round Robin"]:
                        if not intent.processes:
                            st.error("AI recognized a CPU algorithm but could not extract process parameters. Please clarify your prompt.")
                        else:
                            process_list = [{'id': p.id, 'arrival': p.arrival, 'burst': p.burst} for p in intent.processes]
                            if intent.algorithm == "FCFS":
                                df_res, gantt = run_fcfs(process_list)
                            else:
                                q = intent.quantum if intent.quantum else 2
                                if not intent.quantum:
                                    st.caption(f"No quantum specified, using default: {q}")
                                df_res, gantt = run_round_robin(process_list, q)
                            render_cpu_results(intent.algorithm, df_res, gantt)

                    elif intent.algorithm in ["FIFO", "LRU"]:
                        if not intent.pages or not intent.capacity:
                            st.error("AI recognized a Memory algorithm but missed page stream or capacity. Please specify them.")
                        else:
                            if intent.algorithm == "FIFO":
                                faults, hits, history, f_hist = run_fifo(intent.pages, intent.capacity)
                            else:
                                faults, hits, history, f_hist = run_lru_custom(intent.pages, intent.capacity)
                            render_memory_results(intent.algorithm, intent.pages, intent.capacity, faults, hits, history, f_hist)

                except Exception as e:
                    st.error(f"Error parsing simulation: {str(e)}")


with tab_manual:
    st.markdown("### Direct Parameter Configuration")
    st.write("Run OS algorithms directly without needing any API key.")

    sim_domain = st.radio("Simulation Category", ["CPU Scheduling", "Virtual Memory Page Replacement"], horizontal=True)

    if sim_domain == "CPU Scheduling":
        col_algo, col_q = st.columns([2, 1])
        with col_algo:
            cpu_algo = st.selectbox("Select Algorithm", ["First-Come, First-Served (FCFS)", "Round Robin (RR)"])
        with col_q:
            quantum = st.number_input("Time Quantum (for Round Robin)", min_value=1, max_value=20, value=2)

        st.markdown("#### Processes Input")
        default_csv = "id,arrival,burst\nP1,0,4\nP2,1,3\nP3,2,5\nP4,3,2"
        proc_csv = st.text_area("Enter CSV (id, arrival, burst):", value=default_csv, height=120)

        if st.button("▶️ Execute CPU Simulation", type="primary", key="btn_manual_cpu"):
            try:
                lines = [line.strip() for line in proc_csv.strip().split("\n") if line.strip()]
                parsed_procs = []
                for line in lines[1:]:  # skip header
                    parts = [p.strip() for p in line.split(",")]
                    if len(parts) >= 3:
                        parsed_procs.append({
                            'id': parts[0],
                            'arrival': int(parts[1]),
                            'burst': int(parts[2])
                        })
                if not parsed_procs:
                    st.error("Please provide at least one valid process row.")
                else:
                    if "FCFS" in cpu_algo:
                        df_res, gantt = run_fcfs(parsed_procs)
                        render_cpu_results("FCFS", df_res, gantt)
                    else:
                        df_res, gantt = run_round_robin(parsed_procs, int(quantum))
                        render_cpu_results(f"Round Robin (Quantum={quantum})", df_res, gantt)
            except Exception as e:
                st.error(f"Invalid input format: {e}")

    else:
        col_m_algo, col_cap = st.columns([2, 1])
        with col_m_algo:
            mem_algo = st.selectbox("Select Algorithm", ["Least Recently Used (LRU - O(1) Hash+DLL)", "First-In, First-Out (FIFO)"])
        with col_cap:
            capacity = st.number_input("Memory Frame Capacity", min_value=1, max_value=10, value=3)

        page_str = st.text_input("Page Reference String (comma-separated):", value="7, 0, 1, 2, 0, 3, 0, 4, 2, 3")

        if st.button("▶️ Execute Memory Simulation", type="primary", key="btn_manual_mem"):
            try:
                pages = [int(p.strip()) for p in page_str.split(",") if p.strip()]
                if not pages:
                    st.error("Please provide page reference integers.")
                else:
                    if "LRU" in mem_algo:
                        faults, hits, history, f_hist = run_lru_custom(pages, int(capacity))
                        render_memory_results(f"LRU (O(1) Hash Map + DLL, Capacity={capacity})", pages, int(capacity), faults, hits, history, f_hist)
                    else:
                        faults, hits, history, f_hist = run_fifo(pages, int(capacity))
                        render_memory_results(f"FIFO (Capacity={capacity})", pages, int(capacity), faults, hits, history, f_hist)
            except Exception as e:
                st.error(f"Invalid page reference input: {e}")