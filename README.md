# 🎬 YouTube Video Summarizer
## 📘 Building an AI-Powered Video Summarization Tool

I built this tool to solve a problem I face constantly- YouTube videos that are 1-2 hours long where I just need the key takeaways in 2 minutes. Instead of scrubbing through a video or relying on auto-generated chapters, this app extracts the full transcript for free and uses Groq's LLM to generate a clean, structured summary in seconds.

The goal was to build something genuinely useful with minimal complexity- one file, one command, real value.

---

## 🧠 Skills I Developed

### **YouTube Transcript Extraction**
- Using **youtube-transcript-api** to extract transcripts without any API key
- Handling edge cases: videos without captions, private videos, unavailable transcripts
- Parsing multiple URL formats (youtube.com/watch, youtu.be, embed URLs)
- Truncating long transcripts to fit within LLM context windows

### **LLM Summarization with Groq**
- Building a **LangChain** summarization chain with **Groq** for ultra-fast inference
- Designing 4 distinct summary styles via system prompt engineering:
  - Concise (3-5 bullets)
  - Detailed (full breakdown)
  - ELI5 (simple language)
  - Technical (for developers)
- Understanding how prompt design affects output structure and tone

### **Streamlit App Development**
- Building a clean single-file Streamlit application
- Implementing sidebar controls for API key input and style selection
- Embedding YouTube videos directly in the app using `st.video()`
- Adding compression metrics (words in → words out → compression %)
- Implementing a markdown download button for saving summaries

---

## ⚡ What I Built
- YouTube URL parser supporting all common URL formats
- Free transcript extraction with graceful error handling
- 4-style Groq LLM summarization pipeline
- Streamlit UI with video embed, metrics, and download
- Word count and compression ratio display

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Transcript | youtube-transcript-api (free, no key) |
| LLM | Groq - llama-3.1-8b-instant (free) |
| Framework | LangChain |
| Frontend | Streamlit |

---

## 🚀 Run It

```bash
git clone https://github.com/lucckkyyy/YouTube_Video_Summarizer.git
cd YouTube_Video_Summarizer
pip install -r requirements.txt
streamlit run app.py
```

Enter your free Groq API key in the sidebar → paste any YouTube URL → hit Summarize!

Get your free Groq key at [console.groq.com](https://console.groq.com)

---

## 🚀 The Learning Outcome

This project taught me that the best tools are often the simplest ones. By combining a free transcript API with a fast LLM, I built something genuinely useful in a single Python file. The prompt engineering for different summary styles was particularly interesting- small changes in the system prompt produce dramatically different output formats.

---

*Author: Aryan Rajguru | [Portfolio](https://aryanrajguru.com) | [LinkedIn](https://linkedin.com/in/aryanrajguru)*
