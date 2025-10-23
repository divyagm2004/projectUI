import streamlit as st
import requests
 
st.set_page_config(page_title="AI Test Case Generator", layout="wide")
 
GENERATE_URL = "http://127.0.0.1:5000/generate"
HISTORY_URL = "http://127.0.0.1:5000/history"
DELETE_URL = "http://127.0.0.1:5000/delete"
DELETE_ALL_URL = "http://127.0.0.1:5000/delete_all"
 
# --- Session state ---
if "page" not in st.session_state:
    st.session_state.page = "generate"
if "test_cases" not in st.session_state:
    st.session_state["test_cases"] = None  # Ensure test cases are tracked
 
# --- Header ---
col1, col2 = st.columns([9, 1])
with col1:
    st.title("AI Test Case Generator")
with col2:
    if st.button("History"):
        st.session_state.page = "history"
        # Clear the test cases when switching to history
        st.session_state["test_cases"] = None
 
# --- Generate Page ---
if st.session_state.page == "generate":
    model_choice = st.selectbox("Choose AI Model", ["OpenAI", "Gemini"])
    model_key = "openai" if model_choice == "OpenAI" else "gemini"
 
    user_story = st.text_area(
        "Enter User Story",
        placeholder="As a user, I want to reset my password to regain access..."
    )
 
    if st.button("Generate Test Cases"):
        if not user_story.strip():
            st.warning("Please enter a user story.")
        else:
            with st.spinner("Generating test cases..."):
                try:
                    resp = requests.post(
                        GENERATE_URL,
                        json={"user_story": user_story, "model_choice": model_key}
                    )
                    if resp.status_code == 200:
                        result = resp.json()
                        st.session_state["test_cases"] = result.get("test_cases", "")
                        st.markdown(st.session_state["test_cases"])
                    else:
                        st.error(f"Error: {resp.status_code} - {resp.text}")
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")
 
    # Display "Download TXT" only if test cases are generated
    if st.session_state["test_cases"]:
        st.divider()
        st.subheader("Download Latest Test Cases")
        col1, col2 = st.columns(2)
        col1.download_button(
            "Download TXT",
            data=st.session_state["test_cases"],
            file_name="generated_test_cases.txt",
            mime="text/plain",
            key="latest_download"
        )
 
# --- History Page ---
if st.session_state.page == "history":
    st.subheader("Test Cases History")
    if st.button("Back"):
        st.session_state.page = "generate"
        # Clear the test cases when navigating back to the main page
        st.session_state["test_cases"] = None
 
    try:
        history = requests.get(HISTORY_URL, timeout=60).json()
        if history:
            for record in history:
                story_text = record["user_story"]
                cases_text = record["test_cases"]
 
                with st.expander(f"{story_text[:80]}{'...' if len(story_text) > 80 else ''}"):
                    st.markdown(cases_text, unsafe_allow_html=True)
                    col1, col2 = st.columns([2, 1])
 
                    col1.download_button(
                        "Download TXT",
                        data=cases_text,
                        file_name=f"test_case_{record['id']}.txt",
                        mime="text/plain",
                        key=f"download_{record['id']}"
                    )
 
                    if col2.button("Delete", key=f"delete_{record['id']}"):
                        resp = requests.delete(f"{DELETE_URL}/{record['id']}")
                        if resp.status_code == 200:
                            st.success("Test case deleted")
                            # Clear session state after deletion
                            st.session_state["test_cases"] = None  # Clear any generated test cases
                            st.rerun()
                        else:
                            st.error("Failed to delete test case.")
        else:
            st.info("No history found yet.")
    except Exception as e:
        st.warning(f"Could not load history: {e}")
 
    # Clear All History Button (Only on History Page)
    if st.button("Clear All History", key="clear_all"):
        try:
            response = requests.delete(DELETE_ALL_URL)
            if response.status_code == 200:
                st.success("All test cases deleted.")
                st.session_state["test_cases"] = None  # Clear the generated test cases
                st.rerun()
            else:
                st.error("Could not delete all test cases.")
        except Exception as e:
            st.error(f"Error: {e}")