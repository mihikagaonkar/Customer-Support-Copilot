"""
Cassidy Copilot - Core Logic
LLM logic and diagnosis engine.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any
from groq import Groq
from dotenv import load_dotenv
from prompts import get_system_prompt, get_diagnosis_prompt

# Load environment variables from .env file in project root
# This will automatically look for .env file in the current directory and parent directories
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)


def diagnose_workflow(workflow_description: str, error_description: str) -> Dict[str, Any]:
    """
    Diagnose workflow issues using Groq API.
    
    This function:
    - Identifies the most likely root cause
    - Classifies the issue category
    - Provides actionable fix steps
    - Determines if escalation is needed
    
    Args:
        workflow_description: User's description of their workflow
        error_description: User's description of what went wrong
        
    Returns:
        Dictionary with keys:
        - root_cause: str
        - category: str (user_configuration_error, prompt_design_issue, data_input_issue, platform_limitation_bug)
        - recommended_fix: str
        - escalation: bool
    """
    # Get API key from environment variable
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found in environment variables. Please set it in your .env file.")
    
    # Initialize Groq client
    client = Groq(api_key=api_key)
    
    # Get prompts
    system_prompt = get_system_prompt()
    user_prompt = get_diagnosis_prompt(workflow_description, error_description)
    
    # Call Groq API
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=0.7,
        response_format={"type": "json_object"}  # Request JSON response
    )
    
    # Parse JSON response
    response_content = response.choices[0].message.content
    diagnosis = json.loads(response_content)
    
    # Validate response structure
    required_keys = ["root_cause", "category", "recommended_fix", "escalation"]
    for key in required_keys:
        if key not in diagnosis:
            raise ValueError(f"Missing required key in diagnosis response: {key}")
    
    # Ensure escalation is boolean
    if isinstance(diagnosis["escalation"], str):
        diagnosis["escalation"] = diagnosis["escalation"].lower() in ["true", "yes", "1"]
    diagnosis["escalation"] = bool(diagnosis["escalation"])
    
    # Validate category
    valid_categories = [
        "user_configuration_error",
        "prompt_design_issue",
        "data_input_issue",
        "platform_limitation_bug"
    ]
    if diagnosis["category"] not in valid_categories:
        # If category doesn't match, default to user_configuration_error
        diagnosis["category"] = "user_configuration_error"
    
    return diagnosis
