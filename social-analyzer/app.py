# Streamlit UI for Social Media Content Analyzer (NO-ML enhanced suggestions)
import streamlit as st
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from core.pdf_extractor import extract_pdf_text
from core.ocr_extractor import extract_image_text
from core.chunk import split_posts
from core.analyze import analyze_post
from core.suggest import suggest_improvements_pro

st.set_page_config(page_title="Social Media Content Analyzer", page_icon="🧠", layout="centered")
st.title("🧠 Social Media Content Analyzer")
st.caption("Upload PDFs or images; we’ll extract text and suggest engagement improvements.")

uploaded = st.file_uploader("Drag & drop or pick a file", type=["pdf","png","jpg","jpeg","webp","tiff"])
if uploaded:
    with st.spinner("Extracting text..."):
        data = uploaded.read()
        try:
            if uploaded.type == "application/pdf" or uploaded.name.lower().endswith(".pdf"):
                text = extract_pdf_text(data)
            else:
                text = extract_image_text(data)
        except Exception as e:
            st.error(f"Extraction failed: {e}")
            st.stop()

    if not text or not text.strip():
        st.warning("No text found. Try a clearer image or another file.")
        st.stop()

    st.success("Text extracted.")
    with st.expander("Preview extracted text"):
        st.write(text[:3000] + ("..." if len(text) > 3000 else ""))

    posts = split_posts(text) or [text]
    sid = SentimentIntensityAnalyzer()

    overall_scores = []
    for idx, post in enumerate(posts, start=1):
        metrics = analyze_post(post, sid)
        pro = suggest_improvements_pro(post, metrics=metrics)

        score = pro.get("score", 0)
        overall_scores.append(score)
        emoji = "🟢" if score >= 80 else ("🟡" if score >= 60 else "🔴")

        st.markdown(f"### Post {idx} — Score: **{score}/100** {emoji}")
        st.markdown(f"> {post.strip().replace(chr(10), '\\n> ')}")

        st.markdown("**Quick metrics**")
        st.markdown(
            f"- **Words:** {metrics['words']}  \n"
            f"- **Characters:** {metrics['chars']}  \n"
            f"- **URLs:** {metrics['urls']}  \n"
            f"- **Hashtags:** {metrics['hashtags']}  \n"
            f"- **Mentions:** {metrics['mentions']}  \n"
            f"- **Emoji:** {metrics['emoji']}  \n"
            f"- **Sentiment (compound):** {metrics['sentiment']:.2f}"
        )

        sugg_list = pro.get("suggestions", []) or []
        if sugg_list:
            st.markdown("**Suggestions**")
            st.markdown("\n".join([f"- {s}" for s in sugg_list]))
        else:
            st.markdown("_Looks good—minor tweaks only._")

        hashtags = pro.get("hashtags", [])
        cta = pro.get("cta", "")
        if cta or hashtags:
            st.markdown("**Recommended add-ons**")
            if cta:
                st.markdown(f"- **CTA:** {cta}")
            if hashtags:
                st.markdown(f"- **Hashtags:** " + ", ".join([f"#{h}" if not h.startswith('#') else h for h in hashtags]))

        rewrite = pro.get("rewrite", "").strip()
        if rewrite:
            st.markdown("**Suggested rewrite**")
            st.markdown(rewrite)

        st.markdown("---")

    if overall_scores:
        avg_score = round(sum(overall_scores) / len(overall_scores), 1)
        st.markdown(f"#### Overall average score: **{avg_score}/100**")
