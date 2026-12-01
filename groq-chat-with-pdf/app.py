import os
import uuid
import gc
import base64
import tempfile
from dotenv import load_dotenv
import streamlit as st
from llama_index.core import Settings, PromptTemplate, VectorStoreIndex, SimpleDirectoryReader
from llama_index.llms.groq import Groq
from llama_index.embeddings.fastembed import FastEmbedEmbedding

# --- Load environment variables ---
load_dotenv()

# --- Session state ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "id" not in st.session_state:
    st.session_state.id = uuid.uuid4()
if "file_cache" not in st.session_state:
    st.session_state.file_cache = {}

def reset_chat():
    st.session_state.messages = []
    gc.collect()

@st.cache_resource
def load_llm(model_option, api_key):
    if model_option == "Llama 4":
        return Groq(model="meta-llama/llama-4-scout-17b-16e-instruct", api_key=api_key)
    elif model_option == "DeepSeek-R1":
        return Groq(model="deepseek-r1-distill-llama-70b", api_key=api_key)



# --- Sidebar ---
with st.sidebar:
    st.markdown("### Groq Chat with PDF")
    api_key = st.text_input("Groq API Key", type="password", value=os.getenv("GROQ_API_KEY", ""))
    model_option = st.selectbox("Select Model", ["Llama 4", "DeepSeek-R1"])
    st.button("Clear Chat", on_click=reset_chat)

    st.markdown("### Upload PDF")
    uploaded_file = st.file_uploader("Choose a `.pdf` file", type="pdf")

# --- Stop if no key ---
if not api_key:
    st.error("Please enter your Groq API Key.")
    st.stop()

# --- Load LLM ---
llm = load_llm(model_option, api_key)
Settings.llm = llm

# --- Handle PDF ---
query_engine = None
if uploaded_file:
    with tempfile.TemporaryDirectory() as temp_dir:
        file_path = os.path.join(temp_dir, uploaded_file.name)
        with open(file_path, "wb") as f:     #WB Writing bytes
            f.write(uploaded_file.getvalue())

        file_key = f"{st.session_state.id}-{uploaded_file.name}"
        if file_key not in st.session_state.file_cache:
            loader = SimpleDirectoryReader(input_dir=temp_dir, required_exts=[".pdf"], recursive=True)
            docs = loader.load_data()
            embed_model = FastEmbedEmbedding(model_name="BAAI/bge-large-en-v1.5")
            Settings.embed_model = embed_model
            index = VectorStoreIndex.from_documents(docs, show_progress=True)

            query_engine = index.as_query_engine(streaming=True)  #Search engine
            qa_prompt_tmpl_str = (
                "Context information is below.\n"
                "---------------------\n"
                "{context_str}\n"
                "---------------------\n"
                "Answer the query based on the context above. "
                "If unsure, say 'I don't know!'.\n"
                "Query: {query_str}\n"
                "Answer: "
            )
            query_engine.update_prompts({"response_synthesizer:text_qa_template": PromptTemplate(qa_prompt_tmpl_str)})
            st.session_state.file_cache[file_key] = query_engine #add updated text into session state
        else:
            query_engine = st.session_state.file_cache[file_key]

    st.success("PDF Ready for Q&A!")
    # display_pdf(uploaded_file)

# --- Display old messages ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- Chat input ---
if prompt := st.chat_input("Ask a question (PDF or general)..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""

        if query_engine:
            resp = query_engine.query(prompt)
            for chunk in resp.response_gen:
                full_response += chunk
                placeholder.markdown(full_response + "▌")
        else:
            resp = llm.stream_complete(prompt)
            for chunk in resp:
                full_response += chunk.delta
                placeholder.markdown(full_response + "▌")

        placeholder.markdown(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})


