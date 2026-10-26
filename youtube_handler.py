import yt_dlp
import os
import uuid
from werkzeug.utils import secure_filename

def download_youtube_audio(url, output_dir):
    """
    Downloads audio from a YouTube URL and saves it as an MP3.
    """
    print(f"Downloading audio from YouTube: {url}")
    
    # Generate a short random ID to prevent file overwrites if downloading the same song twice
    temp_id = str(uuid.uuid4())[:6]
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(output_dir, f'%(title)s_{temp_id}.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': False
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Extract info and download
            info_dict = ydl.extract_info(url, download=True)
            raw_filename = ydl.prepare_filename(info_dict)
            
            # yt-dlp's prepare_filename returns the original extension (e.g., .webm)
            # The postprocessor converts it to .mp3
            expected_mp3 = os.path.splitext(raw_filename)[0] + '.mp3'
            
            # Clean up the filename for Flask
            safe_title = secure_filename(info_dict.get('title', 'youtube_audio'))
            final_filename = f"{safe_title}_{temp_id}.mp3"
            final_path = os.path.join(output_dir, final_filename)
            
            if os.path.exists(expected_mp3):
                os.rename(expected_mp3, final_path)
                print(f"Download complete: {final_filename}")
                return final_filename, final_path
                
    except Exception as e:
        print(f"YouTube Download Error: {e}")
        
    return None, None