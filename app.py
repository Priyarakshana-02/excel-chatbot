import streamlit as st
import pandas as pd
from groq import Groq
from dotenv import load_dotenv
import os

# Load API key from .env
load_dotenv()
client = Groq(api_key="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")

# Page config
st.set_page_config(page_title="Excel Chatbot", page_icon="📊", layout="wide")
st.title("📊 Excel Chatbot")
st.caption("Upload your Excel file and ask anything about your data!")

# Session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []
if "df" not in st.session_state:
    st.session_state.df = None

# Sidebar - File Upload
with st.sidebar:
    st.header("📁 Upload Excel File")
    uploaded_file = st.file_uploader("Choose your Excel file", type=["xlsx", "xls", "csv"])
    
    if uploaded_file:
        # Read the file
        if uploaded_file.name.endswith(".csv"):
            st.session_state.df = pd.read_csv(uploaded_file)
        else:
            st.session_state.df = pd.read_excel(uploaded_file)
        
        st.success(f"✅ File loaded!")
        st.write(f"**Rows:** {st.session_state.df.shape[0]}")
        st.write(f"**Columns:** {st.session_state.df.shape[1]}")
        st.write(f"**Column names:**")
        for col in st.session_state.df.columns:
            st.write(f"- {col}")

    st.divider()
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# Show data table
if st.session_state.df is not None:
    with st.expander("👀 View your data", expanded=False):
        st.dataframe(st.session_state.df, use_container_width=True)

# Chat interface
st.subheader("💬 Chat")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask anything about your Excel data..."):
    
    # Check if file is uploaded
    if st.session_state.df is None:
        st.warning("⚠️ Please upload an Excel file first!")
    else:
        # Add user message to chat
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Convert dataframe to text for Claude
        data_summary = f"""
        The Excel file has {st.session_state.df.shape[0]} rows and {st.session_state.df.shape[1]} columns.
        
        Column names: {list(st.session_state.df.columns)}
        
        Here is the full data:
        {st.session_state.df.to_string()}
        
        Data types of each column:
        {st.session_state.df.dtypes.to_string()}
        
        Basic statistics:
        {st.session_state.df.describe().to_string()}
        """

        # Send to Groq
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {
                            "role": "system",
                            "content": f"""You are a helpful data analyst assistant. 
                            You have access to an Excel file with the following data:
                            
                            {data_summary}
                            
                            Answer the user's questions based on this data clearly and concisely.
                            If they ask for calculations, do them accurately.
                            If they ask to filter data, show the relevant rows.
                            Always be helpful and explain your answers."""
                        },
                        *[{"role": m["role"], "content": m["content"]} 
                          for m in st.session_state.messages]
                    ]
                )
                
                answer = response.choices[0].message.content
                st.markdown(answer)
        
        # Save assistant response
        st.session_state.messages.append({"role": "assistant", "content": answer})