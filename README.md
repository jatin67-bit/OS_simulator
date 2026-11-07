# 🤖 AI-Native OS Algorithms Simulator

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=Streamlit&logoColor=white)](https://streamlit.io/)
[![Google GenAI](https://img.shields.io/badge/Google%20GenAI-Gemini%202.5-4285F4?logo=google&logoColor=white)](https://ai.google.dev/)
[![Plotly](https://img.shields.io/badge/Visualization-Plotly-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An interactive, dual-mode Operating System simulation suite built with **Streamlit** and **Plotly**. Users can either describe simulation scenarios in conversational natural language powered by **Google Gemini 2.5 Flash** with deterministic Pydantic schemas, or configure parameters directly through the manual GUI without requiring an API key.

---

## 🚀 Features

- **Dual Interaction Modes**:
  - **🤖 AI Agent (Natural Language)**: Extracts processes, arrival times, burst durations, algorithms, time quanta, and page sequences deterministically using `gemini-2.5-flash` with zero-temperature structured JSON schemas.
  - **⚙️ Manual Simulator**: Complete parameter configuration with tabular inputs—no API key required.
- **CPU Scheduling Algorithms**:
  - **First-Come, First-Served (FCFS)**
  - **Round Robin (RR)** with dynamic time quantum handling.
  - Interactive **Plotly Gantt Charts** showing process timelines, idle cycles, and execution intervals.
  - Real-time computation of **Completion Time**, **Turnaround Time (TAT)**, and **Waiting Time (WT)**.
- **Virtual Memory Page Replacement**:
  - **Least Recently Used (LRU)**: Engineered with a custom **Doubly Linked List + Hash Map** achieving true **$\mathcal{O}(1)$ time complexity** for page lookups, evictions, and front-promotions.
  - **First-In, First-Out (FIFO)**
  - Step-by-step memory frame transition matrix color-coding **Hits (✅)** and **Page Faults (❌)** alongside hit ratios.

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    User([User Request]) --> Mode{Input Mode}
    Mode -->|Natural Language| Agent[Google GenAI Agent<br/>gemini-2.5-flash]
    Agent -->|Structured Pydantic Schema| Parser[Simulation Intent Parser]
    Mode -->|Manual GUI| Direct[Direct Form Controls]
    
    Parser --> Dispatcher{Algorithm Router}
    Direct --> Dispatcher
    
    Dispatcher -->|CPU| Sched[CPU Scheduler Engine<br/>FCFS / Round Robin]
    Dispatcher -->|Memory| Mem[Memory Manager Engine<br/>LRU O(1) DLL + Hash / FIFO]
    
    Sched --> Gantt[Plotly Gantt Chart & Metrics Table]
    Mem --> Matrix[Step-by-Step Frame Matrix & Hit Ratios]
```

---

## 📊 Algorithmic Complexity

| Domain | Algorithm | Time Complexity | Auxiliary Space | Key Data Structures |
| :--- | :--- | :--- | :--- | :--- |
| **Memory** | **LRU (Custom)** | $\mathcal{O}(1)$ per page access | $\mathcal{O}(K)$ frames | Hash Map (`dict`) + Doubly Linked List with dummy head/tail |
| **Memory** | **FIFO** | $\mathcal{O}(K)$ per page access | $\mathcal{O}(K)$ frames | Circular Queue / List |
| **CPU** | **FCFS** | $\mathcal{O}(N \log N)$ (sorting) | $\mathcal{O}(N)$ | Sorted array by arrival time |
| **CPU** | **Round Robin** | $\mathcal{O}(N \times \text{cycles})$ | $\mathcal{O}(N)$ | Ready Queue (FIFO) + Remaining burst map |

---

## 🛠️ Technology Stack

- **Frontend & App Framework**: [Streamlit](https://streamlit.io/)
- **Data Analytics**: [Pandas](https://pandas.pydata.org/)
- **Visual Analytics**: [Plotly](https://plotly.com/)
- **AI Structured Parsing**: [Google GenAI Python SDK](https://github.com/google/generative-ai-python) (`gemini-2.5-flash`), [Pydantic v2](https://docs.pydantic.dev/)

---

## 📦 Installation & Setup

### 1. Clone Repository
```bash
git clone https://github.com/jatin67-bit/OS_simulator.git
cd OS_simulator
```

### 2. Set Up Virtual Environment
```bash
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux / macOS:
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🚦 How to Run

1. Start the Streamlit application:
   ```bash
   streamlit run app.py
   ```
2. Open your browser at `http://localhost:8501`.
3. Choose your mode:
   - **AI Agent Mode**: Enter your [Google AI Studio](https://aistudio.google.com/) API key in the sidebar and enter a prompt.
   - **Manual Mode**: Directly enter processes or page reference strings without needing an API key.

### 💡 Example AI Prompts
- **Round Robin**: *"Simulate processes P1, P2, P3 arriving at 0, 1, 2 with bursts 4, 3, 5 using Round Robin quantum 2"*
- **FCFS**: *"Run FCFS on processes: A (arrival 0, burst 3), B (arrival 2, burst 6), C (arrival 4, burst 4)"*
- **LRU**: *"Simulate custom LRU page replacement for string 7, 0, 1, 2, 0, 3, 0, 4 with a frame capacity of 3"*

---

## 📂 Project Structure

```
OS_simulator/
├── agent.py          # Google GenAI integration with Pydantic structured schemas
├── app.py            # Streamlit multi-tab application UI & Plotly Gantt visualizations
├── memory.py         # O(1) LRU (Hash Map + Doubly Linked List) & FIFO algorithms
├── scheduling.py     # CPU Scheduling engines (FCFS, Round Robin with quantum)
├── requirements.txt  # Project dependencies
├── .gitignore        # Git ignore rules (.venv, pycache, env secrets)
└── README.md         # Comprehensive project documentation
```

---

## 👤 Author

**Jatin Chandra Kuchipudi**  
- **GitHub**: [@jatin67-bit](https://github.com/jatin67-bit)  
- **LinkedIn**: [Jatin Kuchipudi](https://www.linkedin.com/in/jatin-kuchipudi-822b2b2a5)  
- **College**: National Institute of Technology Durgapur (NIT Durgapur)  

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for details.
