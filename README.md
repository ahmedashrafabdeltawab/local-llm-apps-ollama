# 🦙 Local & Open-Source LLM Apps (Ollama · Llama 3.2 Vision · Gemma · Groq)

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-local%20LLMs-000000)
![Llama](https://img.shields.io/badge/Llama%203.2-Vision-0467DF?logo=meta&logoColor=white)
![Gemma](https://img.shields.io/badge/Gemma-2B-4285F4?logo=google&logoColor=white)
![LlamaIndex](https://img.shields.io/badge/LlamaIndex-Groq-7B3FE4)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)

Streamlit apps built on **open-weight LLMs**. They run **privately on your own machine** through Ollama, or at high speed on Groq's LPU inference.

| App | Model | What it does |
|---|---|---|
| [`llama-vision-image-chat/`](llama-vision-image-chat/app.py) | **Llama 3.2 Vision** (Ollama, local) | Upload an image and ask questions about it: description, OCR-style reading, visual Q&A. No data leaves the machine |
| [`gemma-chat-web-search/`](gemma-chat-web-search/app.py) | **Gemma 2B** (Ollama, local) | ChatGPT-style chat with streaming and session memory, augmented with **live DuckDuckGo search results** injected into the prompt (lightweight retrieval) |
| [`gemma-chat-web-search/app_instant_answers_api.py`](gemma-chat-web-search/app_instant_answers_api.py) | Gemma 2B | Variant that uses the DuckDuckGo Instant-Answer API |
| [`groq-chat-with-pdf/`](groq-chat-with-pdf/app.py) | **Llama 4 Scout 17B** / **DeepSeek-R1-Distill-Llama-70B** (Groq) | Chat with an uploaded PDF: LlamaIndex `VectorStoreIndex` + FastEmbed embeddings + Groq LLM, with model switching and PDF preview |

## Setup

```bash
# 1. Install Ollama: https://ollama.com
ollama pull llama3.2-vision
ollama pull gemma:2b

# 2. Python deps
pip install -r requirements.txt

# 3. Run any app
streamlit run llama-vision-image-chat/app.py
streamlit run gemma-chat-web-search/app.py
streamlit run groq-chat-with-pdf/app.py     # needs GROQ_API_KEY (.env or sidebar)
```

## Why local LLMs?

- **Privacy:** images and documents never leave the device.
- **Zero inference cost** once the model is pulled.
- **Offline capable** (except web search).

The same Llama 3.2 Vision OCR approach powers menu reading in [Smart Vision](https://github.com/ahmedashrafabdeltawab/smart-vision-assistive-glasses).

## Author

**Ahmed Ashraf AbdelTawab**, AI Engineer · [LinkedIn](https://www.linkedin.com/in/ahmed-ashraf-aa00b5304) · [Kaggle](https://www.kaggle.com/ahmedashraf299)

MIT License.
