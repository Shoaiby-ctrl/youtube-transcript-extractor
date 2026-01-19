# 📺 YouTube AI Examiner

**YouTube AI Examiner** is a powerful web tool that extracts transcripts from YouTube videos. It handles multiple languages, auto-translates captions, and provides clean text output for analysis or AI summarization.

## 🚀 Features
* **Instant Extraction:** Get the full text of a video in seconds.
* **Smart Language Detection:** Prioritizes English, then Hindi/Urdu, then falls back to other languages automatically.
* **Auto-Translation:** Can translate foreign language subtitles into English during extraction.
* **Robust Parsing:** Handles both manual and auto-generated captions (JSON/Dict/Object formats).
* **Clean UI:** Modern, responsive interface with status indicators and copy-friendly text area.

## 🛠️ Tech Stack
* **Backend:** Python (Flask)
* **API:** YouTube Transcript API
* **Frontend:** HTML5, CSS3 (Gradient UI)

## 📦 How to Run
1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Create a `.env` file (optional, if you plan to extend with Gemini later):
    ```bash
    GEMINI_API_KEY=your_key_here
    ```
4.  Run the app:
    ```bash
    python app.py
    ```
5.  Open `http://127.0.0.1:5000`

## 📸 Screenshots
*(Add a screenshot of the result box here)*