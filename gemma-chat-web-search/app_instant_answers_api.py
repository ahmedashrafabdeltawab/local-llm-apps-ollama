
import streamlit as st 
import ollama # pip install ollama 
from PIL import Image 
import os 
import requests 

st.set_page_config(page_title="Local Gemma Chat",page_icon="#",layout="wide") 

#-----Session state------- 
if "messages" not in st.session_state:
    st.session_state.messages=[{"role":"system","content":"You are a helpful assistant."}]
st.title("local Chat with Google Deep Minds")

# web search function 
def web_search(query,max_results=5):
    url="https://api.duckduckgo.com/"
    params={
        "q":query,
        "format":"json",
        "no_redirect":1,
        "no_html":1
    }
    response = requests.get(url,params=params)
    data = response.json()
    results = []
    if data.get("AbstractText"):
        results.append(f"Summary{data.get('AbstractText')} ({data.get('AbstractURL')})")
    for topic in data.get("RelatedTopics",[]):
        if isinstance(topic,dict) and "Text" in topic:
            results.append(f"{topic['Text']} ({topic.get('FirstURL','')})")
    return results[:max_results]
# Display chat History 
for msg in st.session_state.messages:
    if msg["role"] =="user":
        st.chat_message("user").write(msg["content"])
    elif msg["role"]=="assistant":
        st.chat_message("assistant").write(msg["content"])


### Input area
user_input =st.chat_input("Type ur msg")
uploaded_images = st.file_uploader("Upload image",type=["png","jpg","jpeg"],accept_multiple_files=True)

## on new message
if user_input or uploaded_images:
    
    combined_input=""
    search_results = [] 
    if any(word in user_input.lower() for word in ["latest","today","current","search","who is","what is","news"]):
        search_results=web_search(user_input)
        combined_input += user_input
        if search_results:
            combined_input+="\n\nHere is some search data:\n"+"\n".join(search_results)
    st.session_state.messages.append({"role":"user","content":combined_input})
    img_paths =[]
    if uploaded_images:
        os.makedirs("temp_images",exist_ok=True)
        for file in uploaded_images:
            img_path=os.path.join("temp_images",file.name)
            Image.open(file).save(img_path)
            img_paths.append(img_path)
    # showing user msg in chat
    st.chat_message("user").write(user_input)

    # streaming respones 
    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""

        stream = ollama.chat(model="gemma:2b",messages=st.session_state.messages+[{"role":"user","content":user_input,
                                        "images":img_paths if img_paths else []}]
                                        ,stream=True)
        for chunk in stream:
            token = chunk["message"]["content"]
            full_response+=token
            placeholder.write(full_response)
        st.session_state.messages.append({"role":"assistant","content":full_response})


