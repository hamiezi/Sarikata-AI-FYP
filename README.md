# Sarikata.AI 🎙️

**Sarikata.AI** is an automated pipeline for vocal separation, Automatic Speech Recognition (ASR), and contextual lyric translation into Standard Malaysian Malay. 

Developed as a Final Year Project (FYP) at Universiti Utara Malaysia (UUM), this system leverages artificial intelligence to translate song lyrics while preserving musicality based on **Peter Low’s Pentathlon Approach** (Singability, Sense, Naturalness, Rhythm, and Rhyme).

## ✨ Features
* **Vocal Isolation:** Uses Meta's **HTDemucs** to strip instrumental backgrounds and isolate clean vocal tracks, reducing ASR hallucinations.
* **Timestamped Transcription:** Utilizes OpenAI's **Whisper Turbo** to transcribe vocals into precise WebVTT and SRT subtitle formats.
* **Contextual AI Translation:** Integrates the **Gemini API (3.5 Flash Lite)** using constrained prompts to translate lyrics into idiomatic Standard Malaysian Malay without losing the song's rhythmic flow.
* **Media Ingestion:** Supports direct local file uploads (MP3, WAV, MP4) and automated YouTube audio extraction.
* **Bilingual Interface:** A responsive, multilingual GUI (English & Bahasa Melayu) built with Flask and Vanilla JS.

## 🛠️ Tech Stack
* **Backend:** Python 3.10, Flask
* **AI Models:** HTDemucs (Source Separation), Whisper Turbo (ASR)
* **LLM Integration:** Google GenAI SDK (Gemini API)
* **Media Handling:** yt-dlp, FFmpeg

## 🚀 Installation & Setup

**1. Clone the repository**
bash
git clone [https://github.com/yourusername/Sarikata-AI-FYP.git](https://github.com/yourusername/Sarikata-AI-FYP.git)
cd Sarikata-AI-FYP 

**2. Install dependencies**

Bash
pip install -r requirements.txt
(Ensure you have FFmpeg installed on your system for audio processing).

**3. Set up the Environment Variables**
For security, the Gemini API key is not included in this repository. Create a .env file in the root directory and add your key:

Plaintext
GEMINI_API_KEY=your_api_key_here

**4. Run the Application**
Bash
python main.py
The application will be accessible at http://127.0.0.1:5000/.

## 📂 Project Structure
main.py: Flask server, route handling, and background job threading.

audio_processor.py: Handles HTDemucs vocal separation and Whisper transcription.

translator.py: Manages the Gemini API connection, exponential backoff, and VTT parsing.

youtube_handler.py: Manages audio extraction via yt-dlp.

templates/: Contains the frontend HTML interfaces (index.html, player.html).

## 🎓 Academic Context
This prototype was developed to address the limitations of direct machine translation in musical contexts, specifically for the English-to-Malay language pair.
