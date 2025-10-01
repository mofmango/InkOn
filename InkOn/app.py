import os
import streamlit as st
import pytesseract
from PIL import Image
import pdfplumber
from predict import predict

# Configure Tesseract path if needed
# pytesseract.pytesseract.tesseract_cmd = r'C:/Program Files/Tesseract-OCR/tesseract.exe'

st.set_page_config(page_title="계약서 위험 조항 탐지기", layout="wide")

st.title("계약서 위험 조항 탐지기")

uploaded_file = st.file_uploader(
    "계약서를 업로드하세요 (PDF, 이미지, 혹은 텍스트)",
    type=["pdf", "png", "jpg", "jpeg", "txt"]
)

if uploaded_file is not None:
    file_type = uploaded_file.type
    text_content = ""

    # PDF 처리
    if file_type == "application/pdf" or uploaded_file.name.lower().endswith('.pdf'):
        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                text_content += page.extract_text() + "\n"

    # 이미지 처리
    elif file_type.startswith("image/") or any(uploaded_file.name.lower().endswith(ext) for ext in ['.png', '.jpg', '.jpeg']):
        image = Image.open(uploaded_file)
        text_content = pytesseract.image_to_string(image, lang='kor+eng')

    # 텍스트 파일 처리
    else:
        text_content = uploaded_file.read().decode("utf-8")

    # 원문 표시
    st.subheader("계약서 본문")
    st.text_area("", text_content, height=300)

    # 예측 결과
    st.subheader("예측 결과")
    lines = [line.strip() for line in text_content.splitlines() if line.strip()]
    results = []
    for line in lines:
        label = predict(line)
        results.append((line, label))

    # 결과 테이블
    for line, label in results:
        st.write(f"{line} ➡️ **{label}**")
