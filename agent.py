import os
from pydantic import BaseModel, Field
from typing import List, Optional
from google import genai
from google.genai import types

# ==========================================
# 1. DEFINE STRUCTURED OUTPUT BLUEPRINTS
# ==========================================
class ProcessInput(BaseModel):
    id: str = Field(description="The name or ID of the process, e.g., P1, P2")
    arrival: int = Field(description="The arrival time of the process (integer >= 0)")
    burst: int = Field(description="The burst time/execution time of the process (integer > 0)")

class SimulationIntent(BaseModel):
    algorithm: str = Field(description="Must be exactly 'FCFS', 'Round Robin', 'FIFO', or 'LRU'")
    quantum: Optional[int] = Field(None, description="The time quantum/slice if Round Robin is selected. Otherwise None.")
    processes: Optional[List[ProcessInput]] = Field(None, description="List of processes extracted for CPU scheduling algorithms.")
    pages: Optional[List[int]] = Field(None, description="List of page numbers/requests extracted for Memory management algorithms.")
    capacity: Optional[int] = Field(None, description="Number of memory frames/capacity for memory management algorithms.")

# ==========================================
# 2. THE AI AGENT CORE FUNCTION
# ==========================================
def parse_user_prompt(user_prompt: str, api_key: str) -> SimulationIntent:
    """
    Takes raw human text, passes it to Gemini with a strict Pydantic schema, 
    and returns a fully structured object that our backend can run immediately.
    """
    # Initialize the client with the provided API Key
    client = genai.Client(api_key=api_key)
    
    system_instruction = (
        "You are an expert Operating Systems Agent. Your task is to parse user requests "
        "and extract specific operational parameters for CPU scheduling or Virtual Memory simulations. "
        "Ensure data types strictly match the provided schema. If a process ID isn't named, generate names like P1, P2, etc."
    )
    
    # Call Gemini enforcing our Pydantic schema
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.0, # 0.0 makes the model completely deterministic and accurate
            response_mime_type="application/json",
            response_schema=SimulationIntent,
        ),
    )
    
    # The SDK automatically validates and populates the response into our Pydantic object
    return response.parsed