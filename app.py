"""
🎬 YouTube Video Summarizer
Paste a YouTube URL → get an AI-powered summary using Groq LLM.
No API key needed for YouTube — uses free transcript extraction.
"""
import os
import re
import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound, VideoUnavailable
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv()

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="YouTube Summarizer",
    page_icon="🎬",
    layout="centered",
)

st.title("🎬 YouTube Video Summarizer")
st.markdown("*Paste any YouTube URL and get an AI-powered summary in seconds — powered by Groq*")
st.divider()


# ── Helpers ───────────────────────────────────────────────────────────────────
def extract_video_id(url: str) -> str | None:
    """Extract YouTube video ID from various URL formats."""
    patterns = [
        r"(?:v=|\/)([0-9A-Za-z_-]{11}).*",
        r"(?:youtu\.be\/)([0-9A-Za-z_-]{11})",
        r"(?:embed\/)([0-9A-Za-z_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def get_transcript(video_id: str) -> str:
    """Fetch transcript from YouTube."""
    transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
    return " ".join(chunk["text"] for chunk in transcript_list)


def chunk_transcript(transcript: str, max_chars: int = 12000) -> str:
    """Truncate transcript to fit within LLM context window."""
    if len(transcript) <= max_chars:
        return transcript
    return transcript[:max_chars] + "... [transcript truncated for length]"


def summarize(transcript: str, style: str) -> str:
    """Summarize transcript using Groq LLM."""
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.3,
    )

    style_instructions = {
        "Concise (3-5 bullets)": "Summarize in exactly 3-5 bullet points. Be brief and punchy.",
        "Detailed (full breakdown)": "Provide a detailed summary with an overview paragraph followed by key sections covering the main topics discussed.",
        "ELI5 (simple language)": "Summarize as if explaining to a 12-year-old. Use simple words, no jargon, and relatable examples.",
        "Technical (for developers)": "Summarize focusing on technical concepts, frameworks, tools, and implementation details mentioned.",
    }

    prompt = ChatPromptTemplate.from_messages([
        ("system", f"""You are an expert content summarizer.
{style_instructions[style]}
Focus on the most valuable insights and key takeaways.
Do not include filler phrases like 'In this video' or 'The speaker mentions'.
Get straight to the content."""),
        ("human", "Transcript:\n{transcript}"),
    ])

    chain = prompt | llm | StrOutputParser()
    return chain.invoke({"transcript": transcript})


# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.title("⚙️ Settings")

groq_key = st.sidebar.text_input(
    "Groq API Key",
    type="password",
    value=os.getenv("GROQ_API_KEY", ""),
    placeholder="gsk_...",
    help="Get your free key at console.groq.com",
)

if groq_key:
    os.environ["GROQ_API_KEY"] = groq_key

summary_style = st.sidebar.selectbox(
    "Summary Style",
    [
        "Concise (3-5 bullets)",
        "Detailed (full breakdown)",
        "ELI5 (simple language)",
        "Technical (for developers)",
    ],
)

st.sidebar.divider()
st.sidebar.markdown("### 💡 How it works")
st.sidebar.markdown("""
1. Paste a YouTube URL
2. Transcript is extracted for free
3. Groq LLM summarizes it
4. Download your summary!
""")
st.sidebar.markdown("### ✅ Works with")
st.sidebar.markdown("""
- Regular YouTube videos
- Lectures & tutorials
- Podcasts on YouTube
- Conference talks
- News videos
""")

# ── Main UI ───────────────────────────────────────────────────────────────────
url = st.text_input(
    "YouTube URL",
    placeholder="https://www.youtube.com/watch?v=...",
)

summarize_btn = st.button("🚀 Summarize", type="primary", use_container_width=True)

if summarize_btn:
    if not url.strip():
        st.error("Please enter a YouTube URL!")
    elif not os.getenv("GROQ_API_KEY"):
        st.error("Please enter your Groq API key in the sidebar!")
    else:
        # Extract video ID
        video_id = extract_video_id(url)
        if not video_id:
            st.error("❌ Invalid YouTube URL. Please check and try again.")
        else:
            # Step 1: Get transcript
            with st.status("Processing video...", expanded=True) as status:
                st.write("📥 Fetching transcript...")
                try:
                    transcript = get_transcript(video_id)
                    word_count = len(transcript.split())
                    st.write(f"✅ Transcript fetched ({word_count:,} words)")

                    # Step 2: Truncate if needed
                    transcript_chunk = chunk_transcript(transcript)
                    if len(transcript) > 12000:
                        st.write("✂️ Transcript truncated to fit context window")

                    # Step 3: Summarize
                    st.write("🤖 Groq is summarizing...")
                    summary = summarize(transcript_chunk, summary_style)
                    status.update(label="✅ Done!", state="complete")

                except NoTranscriptFound:
                    st.error("❌ No transcript available for this video. Try a video with captions enabled.")
                    st.stop()
                except VideoUnavailable:
                    st.error("❌ Video is unavailable or private.")
                    st.stop()
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    st.stop()

            # Display results
            st.divider()

            # Video embed
            st.markdown(f"### 📺 Video")
            st.video(url)

            st.markdown("### 📝 Summary")
            st.markdown(summary)

            st.divider()

            # Stats
            col1, col2, col3 = st.columns(3)
            col1.metric("📄 Words in Video", f"{word_count:,}")
            col2.metric("📝 Summary Words", len(summary.split()))
            col3.metric("📉 Compression", f"{(1 - len(summary.split())/word_count)*100:.0f}%")

            # Download
            st.download_button(
                "📥 Download Summary",
                data=f"YouTube Summary\nURL: {url}\nStyle: {summary_style}\n\n{summary}",
                file_name="youtube_summary.txt",
                mime="text/plain",
                use_container_width=True,
            )
