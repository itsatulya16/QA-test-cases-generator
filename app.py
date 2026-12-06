import streamlit as st
import pandas as pd
from pydantic import BaseModel
from google import genai
from google.genai.errors import APIError

# 1. Define the structure of a single test case
class TestCase(BaseModel):
    test_id: str
    title: str
    preconditions: str
    steps: str
    expected_result: str
    test_type: str  # e.g., Positive, Negative, Edge Case

class TestSuite(BaseModel):
    test_cases: list[TestCase]

# 2. Build the Streamlit UI
st.set_page_config(page_title="AI Test Case Generator", layout="wide")
st.title("🧪 AI Test Case Generator")

api_key = st.text_area("Enter your gemini api key here:", height=75, placeholder=
"""Steps to Create Your Key
• Sign in: Go to Google AI Studio and log in with your Google account.
• Open API keys: Select the API keys section (often accessible from the left sidebar or key icon) and create key""")

feature_desc = st.text_area(
    "Enter your user story, requirement, or feature description:",
    height=150,
    placeholder="Example: As a user, I want to reset my password via an email link..."
)

if st.button("Generate Test Cases", type="primary"):
    if not feature_desc.strip():
        st.warning("Please enter a feature description first.")
    elif not api_key.strip():
        st.warning("Please enter a api key first.")    
    else:
        with st.spinner("Generating test cases with Gemini..."):
            try:
                
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=f"Generate comprehensive positive, negative, and edge test cases for: {feature_desc}",
                    config={
                        "response_mime_type": "application/json",
                        "response_schema": TestSuite,
                    },
                )
                
                # 3. Display results in a table & offer CSV download
                data = response.parsed.model_dump()["test_cases"]
                df = pd.DataFrame(data)
                
                st.success(f"Generated {len(df)} test cases!")
                st.dataframe(df, use_container_width=True)
                
                csv = df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="Download as CSV",
                    data=csv,
                    file_name="test_cases.csv",
                    mime="text/csv",
                )

            except APIError as e:
                if e.code == 400 or "API_KEY_INVALID" in str(e):
                    st.error("❌ Invalid API Key. Please check your key and try again.")
                elif e.code == 429:
                    st.error("⏳ Rate limit or quota exceeded. Please wait a minute or check your Google AI Studio quota.")
                elif e.code == 503:
                    st.error("🚧 Gemini servers are temporarily overloaded. Please try again in a few seconds.")
                else:
                    st.error(f"❌ Gemini API Error ({e.code}): {e.message}")


