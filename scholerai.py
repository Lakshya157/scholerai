import streamlit as st
import google.generativeai as genai
from datetime import datetime

# Configure Streamlit UI
st.set_page_config(page_title="ScholarAI", page_icon="🎓")
st.title("🎓 ScholarAI: Scholarship & Internship Finder")
st.caption("Your AI assistant for finding educational opportunities")

# API Key Setup
with st.sidebar:
    st.header("🔑 API Configuration")
    api_key = st.text_input("Enter your Gemini API key", type="password")
    if not api_key:
        st.warning("Please enter your Gemini API key to continue")
        st.stop()
    
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        st.success("API connected successfully!")
    except Exception as e:
        st.error(f"API Error: {str(e)}")
        st.stop()

    st.header("🔍 Filters")
    study_level = st.selectbox("Study Level", ["Undergraduate", "Postgraduate", "PhD", "Any"])
    country = st.text_input("Preferred Country", "India")
    field = st.text_input("Field of Study", "Computer Science")
    deadline_range = st.slider("Deadline Within (days)", 1, 180, 60)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hi! I'm ScholarAI. Tell me about your background and I'll find relevant opportunities."}
    ]

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
if prompt := st.chat_input("Example: 'I'm a 2nd year B.Tech student in India looking for scholarships'"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate response
    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching 100+ opportunities..."):
                search_prompt = f"""
                Find 3-5 best matching scholarships or internships for:
                - Student level: {study_level}
                - Country preference: {country}
                - Field: {field}
                - Looking for opportunities closing within {deadline_range} days
                - Additional user details: {prompt}

                Format each opportunity as:
                ### [Name]
                🏷️ **Type**: [Scholarship/Internship]
                🌍 **Location**: [Country/City/Remote]
                🎯 **Eligibility**: [Criteria]
                💰 **Amount/Stipend**: [If available]
                📅 **Deadline**: [Date]
                🔗 **Apply**: [URL]

                Include only currently open opportunities from:
                - Government portals
                - University websites
                - Reputable platforms like internships.com
                - Verified scholarship databases
                """
                
                response = model.generate_content(search_prompt)
                st.markdown(response.text)
                
                # Store the response for follow-up actions
                st.session_state.last_response = response.text
                
                # Follow-up options
                st.divider()
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("📧 Help me draft application email"):
                        if 'last_response' in st.session_state:
                            email_prompt = f"Create professional application email for: {st.session_state.last_response}"
                            email_response = model.generate_content(email_prompt)
                            st.text_area("Draft Email", email_response.text, height=200)
                
                with col2:
                    if st.button("📝 Generate SOP Outline"):
                        if 'last_response' in st.session_state:
                            sop_prompt = f"Create 1-page Statement of Purpose outline for: {st.session_state.last_response}"
                            sop_response = model.generate_content(sop_prompt)
                            st.text_area("SOP Outline", sop_response.text, height=200)
                
                # Append to chat history
                st.session_state.messages.append({"role": "assistant", "content": response.text})
                
        except Exception as e:
            st.error(f"Error generating response: {str(e)}")
            st.session_state.messages.append({"role": "assistant", "content": "Sorry, I encountered an error. Please try again."})

# Footer
st.divider()
st.caption("ℹ️ Note: Always verify details on official websites. Data is AI-generated and may need verification.")