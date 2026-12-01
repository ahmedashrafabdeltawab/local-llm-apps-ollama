import streamlit as st
import ollama  # pip install ollama
from PIL import Image
import os
from duckduckgo_search import DDGS 

st.set_page_config(page_title="Local Gemma Chat", page_icon="#", layout="wide")

#DuckDuckGo search function
def duck_search(query, max_results=5):
    with DDGS() as ddgs:
        results = ddgs.text(query, max_results=max_results)
        return "\n".join([f"{r['title']} - {r['href']}" for r in results])

# ----- Session state -------
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": "You are a helpful assistant."}]
st.title("Local Chat with Google Deep Minds")

# Display chat History
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.chat_message("user").write(msg["content"])
    elif msg["role"] == "assistant":
        st.chat_message("assistant").write(msg["content"])

# Input area
user_input = st.chat_input("Type your message (use 'search:' for web search)")
uploaded_images = st.file_uploader("Upload image", type=["png", "jpg", "jpeg"], accept_multiple_files=True)

# On new message
if user_input or uploaded_images:
    st.session_state.messages.append({"role": "user", "content": user_input})
    img_paths = []
    if uploaded_images:
        os.makedirs("temp_images", exist_ok=True)
        for file in uploaded_images:
            img_path = os.path.join("temp_images", file.name)
            Image.open(file).save(img_path)
            img_paths.append(img_path)

    st.chat_message("user").write(user_input)

    # If message starts with search:, do web search
    if user_input.lower().startswith("search:"):
        query = user_input[len("search:"):].strip()
        search_results = duck_search(query)
        st.chat_message("assistant").write(search_results)
        st.session_state.messages.append({"role": "assistant", "content": search_results})

    else:
        # Streaming response from Ollama
        with st.chat_message("assistant"):
            placeholder = st.empty()
            full_response = ""

            stream = ollama.chat(
                model="gemma:2b",
                messages=st.session_state.messages + [
                    {"role": "user", "content": user_input, "images": img_paths if img_paths else []}
                ],
                stream=True
            )

            for chunk in stream:
                token = chunk["message"]["content"]
                full_response += token
                placeholder.write(full_response)

            st.session_state.messages.append({"role": "assistant", "content": full_response})
