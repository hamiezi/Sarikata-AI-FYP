import subprocess
import os
import whisper
from whisper.utils import get_writer

def separate_vocals(input_filepath, output_dir):
    """
    Runs HTDemucs to isolate vocals from a song.
    Extracts only the vocals to save processing time and storage.
    """
    try:
        command = [
            "demucs",
            "-n", "htdemucs",
            "--two-stems", "vocals",
            "-o", output_dir,
            input_filepath
        ]
        
        print(f"Starting vocal separation for {input_filepath}...")
        subprocess.run(command, check=True)
        
        base_filename = os.path.splitext(os.path.basename(input_filepath))[0]
        vocal_path = os.path.join(output_dir, "htdemucs", base_filename, "vocals.wav")
        
        if os.path.exists(vocal_path):
            print("Vocal separation successful!")
            return vocal_path
        else:
            print("Error: Vocal file not found after processing.")
            return None
            
    except subprocess.CalledProcessError as e:
        print(f"Demucs processing failed: {e}")
        return None

def transcribe_audio(audio_path, output_dir, base_filename):
    """
    Uses Whisper to transcribe the isolated vocal track and generate SRT and VTT files.
    """
    print(f"Starting transcription for {audio_path}...")
    
    # Upgraded to turbo for high accuracy on vocals
    model = whisper.load_model("turbo") 
    
    # condition_on_previous_text=False prevents hallucinations and long 15-second blocks
    result = model.transcribe(audio_path, condition_on_previous_text=False)
    
    srt_writer = get_writer("srt", output_dir)
    srt_writer(result, audio_path, {"max_line_width": 47, "max_line_count": 2, "highlight_words": False})
    
    vtt_writer = get_writer("vtt", output_dir)
    vtt_writer(result, audio_path, {"max_line_width": 47, "max_line_count": 2, "highlight_words": False})
    
    print("Transcription complete and subtitles generated!")
    
    # Whisper strips the audio extension (e.g., 'vocals.wav' becomes 'vocals')
    vocal_stem = os.path.splitext(os.path.basename(audio_path))[0]
    
    generated_srt = os.path.join(output_dir, f"{vocal_stem}.srt")
    generated_vtt = os.path.join(output_dir, f"{vocal_stem}.vtt")
    
    target_srt = os.path.join(output_dir, f"{base_filename}.srt")
    target_vtt = os.path.join(output_dir, f"{base_filename}.vtt")
    
    # Safely rename by removing the target first if it already exists (prevents WinError 183)
    if os.path.exists(generated_srt):
        if os.path.exists(target_srt):
            os.remove(target_srt)
        os.rename(generated_srt, target_srt)
        
    if os.path.exists(generated_vtt):
        if os.path.exists(target_vtt):
            os.remove(target_vtt)
        os.rename(generated_vtt, target_vtt)
    
    return target_vtt