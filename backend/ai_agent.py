import os
from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from groq import Groq
import json

# Initialize Groq client
# Ensure GROQ_API_KEY is set in the environment
groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))
MODEL_NAME = "llama-3.3-70b-versatile"

class ComplaintState(TypedDict):
    raw_text: str
    extracted_data: Optional[dict]
    is_complete: Optional[bool]
    missing_fields: Optional[list]
    severity: Optional[str]
    summary: Optional[str]
    root_cause: Optional[str]

def extract_info(state: ComplaintState):
    prompt = f"""
    Extract the following information from the customer complaint text as a JSON object:
    - CustomerName (string or null)
    - ProductName (string or null)
    - BatchNo (string or null)
    - ManufactureDate (string or null)
    - ExpiryDate (string or null)
    - ComplaintType (string or null)
    - Description (string)
    
    Complaint Text:
    {state['raw_text']}
    
    Output ONLY valid JSON.
    """
    
    try:
        response = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=MODEL_NAME,
            temperature=0,
            response_format={"type": "json_object"}
        )
        content = response.choices[0].message.content
        # Remove potential markdown code blocks
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        
        extracted_data = json.loads(content.strip())
        return {"extracted_data": extracted_data}
    except Exception as e:
        print(f"Extraction Error: {e}")
        return {"extracted_data": {"Description": state['raw_text']}, "summary": f"API Error: {str(e)}"}

def validate_completeness(state: ComplaintState):
    data = state.get("extracted_data", {})
    required = ["CustomerName", "ProductName", "BatchNo"]
    missing = [field for field in required if not data.get(field)]
    
    is_complete = len(missing) == 0
    return {"is_complete": is_complete, "missing_fields": missing}

def assess_risk(state: ComplaintState):
    data = state.get("extracted_data", {})
    desc = data.get("Description", state['raw_text'])
    
    prompt = f"""
    Based on the complaint description, classify the severity as one of: Low, Medium, High, Critical.
    
    Description: {desc}
    
    Output ONLY the severity level word (Low, Medium, High, Critical).
    """
    try:
        response = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=MODEL_NAME,
            temperature=0,
            max_tokens=10
        )
        severity = response.choices[0].message.content.strip()
        if severity not in ["Low", "Medium", "High", "Critical"]:
            severity = "Medium" # Default
        return {"severity": severity}
    except:
        return {"severity": "Medium"}

def generate_summary(state: ComplaintState):
    # If a previous node already caught an error, keep it.
    if state.get("summary") and state["summary"].startswith("API Error"):
        return {"summary": state["summary"]}
        
    data = state.get("extracted_data", {})
    desc = data.get("Description", state['raw_text'])
    
    prompt = f"Write a one-sentence summary of this pharmaceutical product complaint:\n{desc}"
    try:
        response = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=MODEL_NAME,
            temperature=0.3,
            max_tokens=50
        )
        summary = response.choices[0].message.content.strip()
        return {"summary": summary}
    except Exception as e:
        return {"summary": f"Summary Error: {str(e)}"}

def suggest_root_cause(state: ComplaintState):
    data = state.get("extracted_data", {})
    desc = data.get("Description", state['raw_text'])
    
    prompt = f"Suggest 2-3 possible root causes for this pharmaceutical product complaint in bullet points:\n{desc}"
    try:
        response = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=MODEL_NAME,
            temperature=0.5,
            max_tokens=150
        )
        root_cause = response.choices[0].message.content.strip()
        return {"root_cause": root_cause}
    except:
        return {"root_cause": "Unable to determine root cause."}

# Build Graph
workflow = StateGraph(ComplaintState)

workflow.add_node("extract_info", extract_info)
workflow.add_node("validate_completeness", validate_completeness)
workflow.add_node("assess_risk", assess_risk)
workflow.add_node("generate_summary", generate_summary)
workflow.add_node("suggest_root_cause", suggest_root_cause)

workflow.set_entry_point("extract_info")
workflow.add_edge("extract_info", "validate_completeness")
workflow.add_edge("validate_completeness", "assess_risk")
workflow.add_edge("assess_risk", "generate_summary")
workflow.add_edge("generate_summary", "suggest_root_cause")
workflow.add_edge("suggest_root_cause", END)

complaint_app = workflow.compile()

def process_complaint_text(text: str):
    initial_state = {"raw_text": text}
    result = complaint_app.invoke(initial_state)
    return result
