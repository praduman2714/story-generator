import streamlit as st
from api_client import fetch_news_free
from datetime import datetime, time, timezone
import re

# PDF
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


# -------- PDF Export Utility -------- #
def generate_pdf(text, filename="story.pdf"):
    doc = SimpleDocTemplate(filename)
    styles = getSampleStyleSheet()
    pdf_story = []

    for block in text.split("\n\n"):  # paragraph spacing
        pdf_story.append(Paragraph(block.replace("\n", "<br/>"), styles["Normal"]))
        pdf_story.append(Spacer(1, 10))

    doc.build(pdf_story)
    return filename


# -------- Parse Cards From Story -------- #
def parse_story_to_cards(story_text):
    # Split on each date entry
    entries = re.split(r"\n(?=[A-Z][a-z]+\s+\d{4}\s+—\s+)", story_text)
    
    data = []

    for e in entries:
        m = re.search(
            r"(?P<date>[A-Za-z]+\s+\d{4})\s+—\s+(?P<category>.+?)\n"
            r"Title:\s*\"?(?P<title>.+?)\"?\n"
            r"Source:\s*(?P<source>.+?)\n"
            r"(?:Location:\s*(?P<location>.+?)\n)?"
            r"(?:Impact Rating|Impact rating):\s*(?P<impact>.+?)\n"
            r"Key Findings:\s*(?P<findings>.+?)\n"
            r"Relevance.*?:\s*(?P<relevance>.+)",
            e,
            re.DOTALL
        )

        if m:
            data.append({
                "date": m.group("date").strip(),
                "category": m.group("category").strip(),
                "title": m.group("title").strip(),
                "source": m.group("source").strip(),
                "doi": "-",  # You can parse DOI later if needed
                "location": (m.group("location") or "-").strip(),
                "impact": m.group("impact").strip(),
                "findings": m.group("findings").strip(),
                "relevance": m.group("relevance").strip()
            })

    return data



# -------- UI Card Renderer -------- #
def render_research_card(date, category, title, source, doi, location, impact, key_findings, relevance):
    st.markdown(f"""
        <div class="research-card">
            <div class="research-title">{date} — {category}</div>
            <div class="research-meta">
                🧬 <b>{title}</b><br>
                📰 Source: {source}<br>
                🔗 DOI/Ref: {doi}<br>
                🌍 Location: {location}<br>
                📊 Impact: <b>{impact}</b>
            </div>
            <div class="research-section">✅ Key Findings</div>
            <div>{key_findings}</div><br>
            <div class="research-section">🎯 Relevance</div>
            <div>{relevance}</div>
        </div>
    """, unsafe_allow_html=True)


# -------- Streamlit UI Setup -------- #
st.set_page_config(page_title="📰 News Story Generator", page_icon="🗞️", layout="wide")

st.markdown("""
<style>
.main-title { font-size: 2.5rem; font-weight: 700; color: #2C3E50; text-align: center; margin-bottom: .5rem; }
.subtext { text-align: center; color: #7F8C8D; font-size: 1.15rem; margin-bottom: 2rem; }

.story-card { background:#F8FAFC; border-radius: 15px; padding:25px; box-shadow:0 2px 10px rgba(0,0,0,0.05); margin-bottom:20px; }
.story-content { color:#111827; line-height:1.65; font-size:1.05rem; white-space:pre-wrap; }
.meta-info { color:#6B7280; font-size:.9rem; margin-bottom:8px; }

.research-card {
    background: #ffffff;
    padding: 22px;
    border-radius: 14px;
    margin-bottom: 18px;
    box-shadow: 0 4px 14px rgba(0,0,0,0.06);
    border-left: 6px solid #4F46E5;
}
.research-title { font-size: 1.15rem; font-weight: 700; color: #1E293B; }
.research-meta { font-size: .9rem; color: #64748B; margin-bottom: 6px; }
.research-section { font-weight: 600; color: #334155; margin-top: 10px; }

hr.dashed { border:0; border-top:1px dashed #A8A8A8; margin:12px 0; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">📰 News Story Generator</div>', unsafe_allow_html=True)
st.markdown('<div class="subtext">Fetch and summarize the latest news into a clear timeline with scientific context</div>', unsafe_allow_html=True)


# -------- Inputs -------- #
query = st.text_input("🔍 Enter a topic:", placeholder="malaria, mRNA vaccines, CRISPR")

col1, col2 = st.columns(2)
with col1:
    from_date = st.date_input("📅 From Date", value=None)
with col2:
    to_date = st.date_input("📅 To Date", value=None)

story_type = st.selectbox("📚 Story Type", ["both", "context", "background"])

def to_iso8601_utc(d, start=True):
    if not d: return None
    t = time.min if start else time.max
    dt = datetime.combine(d, t).replace(tzinfo=timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


# -------- Generate -------- #
if st.button("🚀 Generate Story", use_container_width=True):

    if not query.strip():
        st.warning("Enter a topic first.")
        st.stop()

    with st.spinner("Gathering evidence & generating timeline... ⏳"):
        payload = {"topic": query, "storyType": story_type.lower()}
        if from_date: payload["fromDate"] = to_iso8601_utc(from_date)
        if to_date: payload["toDate"] = to_iso8601_utc(to_date, start=False)

        news_data = fetch_news_free(payload)

        if not news_data or news_data.get("status") != "success":
            st.error("❌ Backend returned no results.")
            st.stop()

    st.success(f"✅ Retrieved {len(news_data.get('results', []))} articles")
    time_taken = news_data.get("time_taken")
    if time_taken:
        st.info(f"⏱️ **Processing Time:** {time_taken}")

    phase1 = news_data.get("phase1") or news_data.get("context") or news_data.get("background")
    story = news_data.get("story", "").replace("\\n\\n", "\n\n").strip()

    if not phase1 and story:
        split = story.split("###")[0].strip()
        if len(split) > 40:  # avoid tiny accidental fragments
            phase1 = split
    if phase1:
        st.markdown("## 🧠 Scientific Background")
        formatted_phase1 = (
            phase1.strip()
                  .replace("\\n\\n", "\n\n")
                  .replace("\n\n", "<br><br>")
                  .replace("\n", "<br>")
        )
        st.markdown(f"<div class='story-card'><div class='story-content'>{formatted_phase1}</div></div>", unsafe_allow_html=True)
        st.markdown("---")


    # -------- ✅ Phase-2: Category Timeline With Research Cards -------- #
    st.markdown("## 🗂️ Category-Wise Timeline")

    view_mode = st.radio("🪄 View Mode", ["Card View", "Text View"], horizontal=True)

    parts = re.split(r"### (.*? Tab)", story)
    tab_data = []

    for i in range(1, len(parts), 2):
        title = parts[i].replace(" Tab", "").strip()
        content = parts[i+1].strip() if i+1 < len(parts) else ""
        tab_data.append((title, content))

    if not tab_data:
        tab_data = [("Full Story", story)]

    tabs = st.tabs([t for t, _ in tab_data])

    for (title, content), tab in zip(tab_data, tabs):
        with tab:
            cards = parse_story_to_cards(content)
            if view_mode == "Card View" and cards:
                for c in cards:
                    render_research_card(
                        c["date"], c["category"], c["title"],
                        c["source"], c["doi"], c["location"],
                        c["impact"], c["findings"], c["relevance"]
                    )
            else:
                clean = content.replace("\n\n", "<br><br>").replace("\n", "<br>")
                st.markdown(f"""
                <div class='story-card'>
                    <div class='meta-info'>
                        🧾 <b>{query.title()}</b> &nbsp;&nbsp; | &nbsp; 📂 {title} <br>
                        📅 {datetime.now().strftime('%d %b %Y')}
                    </div>
                    <div class='story-content'>{clean}</div>
                </div>
                """, unsafe_allow_html=True)


    # -------- Download Buttons -------- #
    st.download_button("💾 Download TXT", story, f"{query}_story.txt")

    if st.button("📄 Export PDF"):
        filename = generate_pdf(story, f"{query}_story.pdf")
        with open(filename, "rb") as f:
            st.download_button("⬇️ Download PDF", f, file_name=f"{query}_story.pdf", mime="application/pdf")


    # -------- Articles -------- #
    st.markdown("---")
    st.markdown("## 📰 Source Articles")

    for i, art in enumerate(news_data.get("results", []), 1):
        with st.expander(f"{i}. {art.get('title', 'No title')}"):
            st.write(f"**Source:** {art.get('source','Unknown')}")
            if art.get("url"): st.write(f"[Read Article]({art['url']})")
            st.write("**Summary:**")
            st.write(art.get("summary","No summary"))


st.caption("⚙️ Powered by RAG + Local LLM (Ollama / Cloud) — GPT-5 Story Engine")
