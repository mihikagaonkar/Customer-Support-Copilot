"""
Cassidy Copilot - Streamlit UI
UI-only module for workflow debugging interface.
"""

import streamlit as st
from utils import diagnose_workflow

# Import Groq errors for graceful error handling
try:
    from groq import APIError, APIConnectionError, APIStatusError
except ImportError:
    # Fallback: use base Exception if specific error types aren't available
    APIError = Exception
    APIConnectionError = ConnectionError
    APIStatusError = Exception

# Page config
st.set_page_config(
    page_title="Customer Support Copilot: AI Workflow Debugger",
    page_icon="🔍",
    layout="wide"
)

# App title and description
st.title("Customer Support Copilot: AI Workflow Debugger")
st.markdown("This tool diagnoses no-code AI workflow failures using AI-powered analysis.")

# Input section
st.header("Input")

# Text area for workflow description
workflow_description = st.text_area(
    "Describe your workflow",
    height=200,
    placeholder="Enter a detailed description of your workflow, including steps, tools, and configurations...",
    help="Provide as much detail as possible about your workflow structure"
)

# Text area for error description
error_description = st.text_area(
    "What went wrong?",
    height=200,
    placeholder="Describe the issue, error messages, unexpected behavior, or symptoms you're experiencing...",
    help="Include error messages, logs, or any relevant details about the failure"
)

# Primary action button
diagnose_button = st.button(
    "Diagnose Issue",
    type="primary",
    use_container_width=True
)

# Output section
st.header("Diagnosis Results")

# Handle diagnosis when button is clicked
if diagnose_button:
    # Validate inputs
    if not workflow_description.strip():
        st.warning("📝 Please provide a description of your workflow to continue.")
    elif not error_description.strip():
        st.warning("📝 Please describe what went wrong so we can diagnose the issue.")
    else:
        # Call diagnosis function with loading spinner
        with st.spinner("🔍 Analyzing your workflow issue... This may take a few moments."):
            try:
                diagnosis = diagnose_workflow(workflow_description, error_description)
                
                # Store in session state for display
                st.session_state.diagnosis = diagnosis
                st.session_state.last_workflow = workflow_description
                st.session_state.last_error = error_description
                
                # Show success message
                st.success("✅ Diagnosis complete!")
                
            except ValueError as e:
                # Configuration errors (e.g., missing API key)
                error_msg = str(e)
                if "GROQ_API_KEY" in error_msg:
                    st.error("🔑 **API Key Missing**")
                    st.info("""
                    To use Cassidy Copilot, you need to configure your Groq API key.
                    
                    1. Create a `.env` file in the project root
                    2. Add: `GROQ_API_KEY=your_key_here`
                    3. Restart the application
                    
                    Get your API key from: https://console.groq.com/
                    """)
                else:
                    st.error(f"⚠️ Configuration Issue: {error_msg}")
                    
            except APIStatusError as e:
                # Handle rate limits and HTTP status errors
                status_code = getattr(e, 'status_code', None)
                if status_code == 429:
                    st.error("⏱️ **Rate Limit Exceeded**")
                    st.info("""
                    We've hit the API rate limit. Please wait a moment and try again.
                    If this persists, check your Groq account usage limits.
                    """)
                else:
                    st.error("🔌 **API Error**")
                    st.info(f"""
                    We encountered an issue with the Groq API: {str(e)}
                    
                    Please try again in a moment. If the error persists, contact support.
                    """)
                
            except APIConnectionError:
                st.error("🌐 **Connection Error**")
                st.info("""
                Unable to connect to the Groq API. Please check your internet connection
                and try again. If the problem persists, there may be a service outage.
                """)
                
            except APIError as e:
                st.error("🔌 **API Error**")
                st.info(f"""
                We encountered an issue with the Groq API: {str(e)}
                
                Please try again in a moment. If the error persists, contact support.
                """)
                
            except Exception as e:
                # Catch-all for unexpected errors
                st.error("❌ **Unexpected Error**")
                st.info(f"""
                Something unexpected went wrong: {str(e)}
                
                Please try again, or contact support if the issue persists.
                """)
                # Optionally log full error for debugging (commented out for production)
                # st.exception(e)

# Display diagnosis results
if "diagnosis" in st.session_state:
    diagnosis = st.session_state.diagnosis
    
    # Add divider for visual separation
    st.divider()
    
    # Root Cause section
    st.subheader("🔍 Root Cause")
    st.markdown(diagnosis["root_cause"])
    
    # Category section with visual badge
    st.subheader("📋 Category")
    category_labels = {
        "user_configuration_error": "🔧 User Configuration Error",
        "prompt_design_issue": "✍️ Prompt Design Issue",
        "data_input_issue": "📊 Data/Input Issue",
        "platform_limitation_bug": "🐛 Platform Limitation/Bug"
    }
    category_label = category_labels.get(
        diagnosis["category"], 
        diagnosis["category"].replace("_", " ").title()
    )
    
    # Display category with styled container
    st.markdown(f"**{category_label}**")
    
    # Category descriptions for context
    category_descriptions = {
        "user_configuration_error": "This issue is likely due to how the workflow is configured. Review the recommended fix below.",
        "prompt_design_issue": "The problem appears to be in the prompt design or structure. Adjustments to the prompt should resolve this.",
        "data_input_issue": "The issue is related to the input data format, quality, or structure. Check your data inputs.",
        "platform_limitation_bug": "This may be a platform limitation or bug. Escalation may be required."
    }
    description = category_descriptions.get(diagnosis["category"], "")
    if description:
        st.caption(description)
    
    # Recommended Fix section
    st.subheader("💡 Recommended Fix")
    st.markdown(diagnosis["recommended_fix"])
    
    # Escalation Needed section with clear visual indicator
    st.subheader("🚨 Escalation Needed")
    
    escalation_status = "YES" if diagnosis["escalation"] else "NO"
    
    if diagnosis["escalation"]:
        # Escalation required
        st.error(f"**{escalation_status}** — This issue should be escalated to the engineering team.")
        st.info("""
        **Next Steps:**
        - Create a support ticket with the workflow description and error details
        - Include this diagnosis report
        - Tag as "Engineering Escalation Required"
        """)
    else:
        # No escalation needed
        st.success(f"**{escalation_status}** — This issue can be resolved by following the recommended fix above.")
        st.info("""
        **Next Steps:**
        - Follow the recommended fix steps above
        - Test the workflow after making changes
        - If the issue persists, try the diagnosis again with updated information
        """)

else:
    # Show helpful placeholders when no diagnosis available
    st.divider()
    
    st.subheader("🔍 Root Cause")
    st.info("👆 Fill in the workflow and error descriptions above, then click 'Diagnose Issue' to get started.")
    
    st.subheader("📋 Category")
    st.info("👆 The issue category will be automatically classified after diagnosis.")
    
    st.subheader("💡 Recommended Fix")
    st.info("👆 Step-by-step fix instructions will appear here after diagnosis.")
    
    st.subheader("🚨 Escalation Needed")
    st.info("👆 We'll determine if this issue needs engineering escalation after analysis.")
