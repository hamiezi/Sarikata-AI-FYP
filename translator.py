import os
import re
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def parse_vtt(vtt_path):
    with open(vtt_path, 'r', encoding='utf-8') as f:
        content = f.read()

    cue_pattern = re.compile(
        r'(\d{2}:\d{2}\.\d{3}\s*-->\s*\d{2}:\d{2}\.\d{3}|\d{2}:\d{2}:\d{2}\.\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}\.\d{3})\n(.*?)(?=\n\n|\Z)',
        re.DOTALL
    )

    cues = []
    for match in cue_pattern.finditer(content):
        timestamp = match.group(1).strip()
        text = match.group(2).strip()
        if text:
            cues.append({'timestamp': timestamp, 'text': text})
    return cues

def translate_lyrics_gemini(cues, direction="en_to_ms"):
    lines = [f"{i+1}. {cue['text']}" for i, cue in enumerate(cues)]
    lyrics_block = "\n".join(lines)

    if direction == "ms_to_en":
        target_lang = "Natural, Poetic English"
        system_instruction = (
            "You are an expert song lyricist. Translate Malaysian Malay song lyrics into natural, singable English. "
            "Preserve Malaysian cultural nuances and poetic metaphors. Translate according to Peter Low's Pentathlon Approach: "
            "1. Singability (matches vocal flow and open vowels) "
            "2. Sense (preserves emotional intent without distorting the core subject) "
            "3. Naturalness (idiomatic, natural English phrasing) "
            "4. Rhythm (matches syllable cadence and beat) "
            "5. Rhyme (preserves rhyme schemes where possible). "
            "Strict Rule: Return ONLY the numbered translated lines matching the exact count. No other text."
        )
    else:
        target_lang = "Bahasa Melayu Malaysia (Standard)"
        system_instruction = (
            "You are an expert song lyricist. Your target language is strictly Standard Malaysian Malay. "
            "Do NOT use Indonesian vocabulary. Translate according to Peter Low's Pentathlon Approach: "
            "1. Kebolehan nyanyian (matches vocal flow) "
            "2. Kesetiaan makna (preserves emotional intent without changing the core subject) "
            "3. Keaslian bahasa (natural Malaysian phrasing) "
            "4. Irama dan ritma (matches syllable cadence) "
            "5. Penyegerakan rima (preserves rhyme schemes where possible). "
            "Strict Rule: Return ONLY the numbered translated lines matching the exact count. No other text."
        )

    prompt = f"Translate the following song lyric lines into {target_lang}. Keep the exact same line numbering (1, 2, 3...):\n\n{lyrics_block}"

    max_retries = 4
    base_delay = 2

    for attempt in range(max_retries):
       models_to_try = [
        'gemini-4-hydrogen',
        'gemini-3.8-flash',
        'gemini-3.5-flash-lite'
    ]

    response = None
    last_error = None

    for model_name in models_to_try:
        try:
            print(f"Trying model: {model_name}...")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.3
                )
            )
            print(f"✅ Translation succeeded using {model_name}")
            break
        
        except Exception as e:
            error_msg = str(e)
            last_error = e
            if "503" in error_msg or "UNAVAILABLE" in error_msg or "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                print(f"⚠️ {model_name} unavailable/limited. Switching to next model...")
                continue
            else:
                raise e

    if response is None:
        raise last_error
    raw_output = response.text.strip()

    translated_lines = {}
    for line in raw_output.split("\n"):
        match = re.match(r"^(\d+)[\.\)]\s*(.+)", line.strip())
        if match:
            idx = int(match.group(1)) - 1
            translated_lines[idx] = match.group(2).strip()

    translated_cues = []
    for i, cue in enumerate(cues):
        translated_text = translated_lines.get(i, cue['text'])
        translated_cues.append({
            'timestamp': cue['timestamp'],
            'text': translated_text
        })

    return translated_cues

def save_vtt(cues, output_path):
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("WEBVTT\n\n")
        for cue in cues:
            f.write(f"{cue['timestamp']}\n{cue['text']}\n\n")
    return output_path

def process_translation(original_vtt_path, output_dir, base_filename, direction="en_to_ms"):
    print(f"Translating {original_vtt_path} ({direction}) using Gemini 3.5 Flash Lite...")
    cues = parse_vtt(original_vtt_path)

    if not cues:
        return None

    translated_cues = translate_lyrics_gemini(cues, direction=direction)
    translated_vtt_path = os.path.join(output_dir, f"{base_filename}_translated.vtt")
    save_vtt(translated_cues, translated_vtt_path)

    return translated_vtt_path