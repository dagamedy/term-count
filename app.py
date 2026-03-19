import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import re
import docx2txt
import nltk
from nltk.corpus import wordnet
from io import StringIO

# ดาวน์โหลดฐานข้อมูลภาษา (ทำครั้งแรกครั้งเดียว)
@st.cache_resource
def download_nltk_data():
    nltk.download('wordnet')
    nltk.download('omw-1.4')

download_nltk_data()

st.set_page_config(page_title="Word Analyzer & Synonym Helper", layout="wide")

# --- ฟังก์ชันหาคำพ้องความหมาย (Synonyms) ---
def get_synonyms(word):
    synonyms = set()
    for syn in wordnet.synsets(word):
        for l in syn.lemmas():
            synonyms.add(l.name().replace('_', ' '))
    if word in synonyms:
        synonyms.remove(word) # เอาคำเดิมออก
    return list(synonyms)

def clean_text(text):
    stopwords = set(["a", "an", "the", "and", "or", "is", "am", "are", "was", "were", "to", "of", "in", "on", "it", "my", "you"])
    words = re.findall(r'\b[a-z]{2,}\b', text.lower())
    return [w for w in words if w not in stopwords]

# --- UI ส่วนหัว ---
st.title("📝 Word Discovery & Synonym Assistant")
st.info("คำแนะนำ: อัปโหลดไฟล์เพื่อวิเคราะห์คำซ้ำ และค้นหาคำใหม่ๆ มาใช้แทนเพื่อความหลากหลาย")

uploaded_file = st.file_uploader("อัปโหลดไฟล์ (.txt หรือ .docx)", type=["txt", "docx"])

if uploaded_file:
    # อ่านไฟล์
    if uploaded_file.type == "text/plain":
        raw_text = StringIO(uploaded_file.getvalue().decode("utf-8")).read()
    else:
        raw_text = docx2txt.process(uploaded_file)

    # แบ่งหน้าจอเป็น 2 ฝั่ง
    col_left, col_right = st.columns([1, 1])

    all_words = clean_text(raw_text)
    df = pd.DataFrame(all_words, columns=['Word'])
    top_words = df['Word'].value_counts().head(30).reset_index()
    top_words.columns = ['Word', 'Count']

    with col_left:
        st.write("### 📊 คำที่ใช้บ่อยที่สุด")
        st.dataframe(top_words, use_container_width=True)
        
        # ฟีเจอร์ค้นหา Synonym
        st.write("---")
        target_word = st.selectbox("เลือกคำที่ต้องการหาคำพ้อง (Synonym):", top_words['Word'])
        
        if target_word:
            syns = get_synonyms(target_word)
            if syns:
                st.success(f"คำที่ใช้แทน **'{target_word}'** ได้แก่:")
                st.write(", ".join(syns[:10])) # แสดง 10 คำแรก
            else:
                st.warning("ไม่พบคำพ้องความหมายในฐานข้อมูล")

    with col_right:
        st.write("### 💡 การเพิ่มความหลากหลาย (Vocabulary Variety)")
        # แสดงกราฟ
        fig, ax = plt.subplots()
        ax.barh(top_words['Word'][:10][::-1], top_words['Count'][:10][::-1], color='orange')
        ax.set_title("Top 10 Overused Words")
        st.pyplot(fig)

        st.write("### 📖 ตัวอย่างเนื้อหาต้นฉบับ")
        st.text_area("Original Text Preview (200 chars):", raw_text[:500] + "...", height=200)

# สรุปท้ายหน้า
st.caption("หมายเหตุ: ฟีเจอร์ Synonym รองรับเฉพาะภาษาอังกฤษผ่านฐานข้อมูล WordNet")
