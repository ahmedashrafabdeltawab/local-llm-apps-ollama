import streamlit as st 
import ollama 
from PIL import Image 


st.set_page_config(page_title="LLama Vision" , layout="wide")

st.title("llama vision")

# adding clear button on top 
col1 , col2 = st.columns(2)
with col2:
    if st.button("Clear"):
        if "results" in st.session_state:
            del st.session_state["results"]
    st.rerun()

st.markdown("Extract text using LLama Vision 3.2", unsafe_allow_html=True)
with st.sidebar:
    st.header("Upload Image")
    upload_file = st.file_uploader("Upload Image",type=["png","jpg","jpeg"])
    if upload_file is not None:
        image = Image.open(upload_file)
        st.image(image , caption="Uploaded Image")

    if st.button("Extracting"):
        with st.spinner("Processing Image...."):
            try:
                response = ollama.chat(model="llama3.2-vision",messages=[{
                    "role":"user" , "content":"""Analyze the text in the provided image. and extract all readable
                                        content and present it in a structured markdown format , be consice and well organized, ensue proper
                                        formatting (headings lists code blocks) as nessacary to represent the content effienctly """,
                                        "images":[upload_file.getvalue()]
                                    }])
                st.session_state["results"]=response.message.content
            except Exception as e :
                st.error("Processed error" , e)

if "results" in st.session_state:
    st.markdown(st.session_state["results"])
else:
    st.info("Upload an image and click extract")