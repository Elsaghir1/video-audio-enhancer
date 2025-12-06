"""
Video Audio Enhancement Script
===============================
This script automates the process of enhancing audio in video files using Auphonic.

Workflow:
1. Extract audio from video files as MP3
2. Upload audio to Auphonic for enhancement (noise reduction, leveling, etc.)
3. Wait for Auphonic to process the audio
4. Download the enhanced audio
5. Merge enhanced audio back with original video

Requirements:
- ffmpeg installed and accessible in PATH
- requests library: pip install requests
- Auphonic API key
"""

import os
import subprocess
import requests
import time
import json

# ================================
# CONFIGURATION
# ================================

# Get your API key from: https://auphonic.com/account/
AUPHONIC_API_KEY = "Your_API_Key"

VIDEO_FOLDER = "videos"              
AUDIO_FOLDER = "extracted_audio"     # Temporary: Extracted raw audio files
ENHANCED_FOLDER = "enhanced_audio"   # Temporary: Enhanced audio from Auphonic
OUTPUT_FOLDER = "output_videos"      # Output: Final videos with enhanced audio


# ================================
# 1) Extract Audio as MP3 Using FFmpeg
# ================================
def extract_audio(video_path, output_path):
    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-vn",           
        "-acodec", "mp3",
        output_path
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print("Audio extracted:", output_path)


# ================================
# 2) Upload to Auphonic + Start Production
# ================================
def auphonic_upload_and_process(audio_path):
    url = "https://auphonic.com/api/simple/productions.json"
    headers = {"Authorization": f"bearer {AUPHONIC_API_KEY}"}
    data = {
        "title": os.path.basename(audio_path),
        "preset": "auphonic_speech_cleaner",        # Preset for speech enhancement (you can change it as your needs)
        "action": "start",
    }
    files = {"input_file": open(audio_path, "rb")}

    response = requests.post(url, headers=headers, data=data, files=files)
    if response.status_code != 200:
        print("Error uploading:", response.text)
        return None

    try:
        production = response.json()["data"]
        return production["uuid"]
    except Exception as e:
        print("Error parsing Auphonic response:", e)
        return None


# ================================
# 3) Wait for Auphonic To Finish + Download
# ================================
def auphonic_wait_and_download(uuid, out_path):
    headers = {"Authorization": f"bearer {AUPHONIC_API_KEY}"}
    status_url = f"https://auphonic.com/api/production/{uuid}.json"

    while True:
        r = requests.get(status_url, headers=headers)
        try:
            data = r.json()["data"]
        except Exception:
            print("Waiting for Auphonic to respond...")
            time.sleep(5)
            continue

        print("Status:", data["status_string"])
        if data["status_string"] == 'Done':  # Finished
            break
        time.sleep(5)

    # Download enhanced audio
    output_url = data["output_files"][0]["download_url"]
    audio_data = requests.get(output_url, headers=headers).content
    with open(out_path, "wb") as f:
        f.write(audio_data)
    print("Downloaded enhanced audio:", out_path)


# ================================
# 4) Merge Enhanced Audio + Video as MP4
# ================================
def merge_audio_video(video_path, audio_path):
    base_name = os.path.splitext(os.path.basename(video_path))[0]
    output_path = os.path.join(OUTPUT_FOLDER, base_name + ".mp4")

    # Get video duration using ffprobe
    cmd_duration = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        video_path
    ]
    result = subprocess.run(cmd_duration, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    duration = float(result.stdout)


    # FFmpeg command: trim from audio while merging
    if duration < 30:
        cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", audio_path,
        "-c:v", "copy",     # keep original video codec
        "-c:a", "aac",      # encode audio for MP4
        "-map", "0:v",
        "-map", "1:a",
        "-shortest",        # stop encoding at the shortest stream length
        output_path
    ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-ss", "6.35",      # skip 6.35 seconds of next input (audio) (the jingles from auphonic)
            "-i", audio_path,
            "-c:v", "copy",     # keep original video codec
            "-c:a", "aac",      # encode audio for MP4
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-shortest",        # stop encoding at the shortest stream length
            output_path
        ]
   
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print("Merged video:", output_path)
    return output_path


# ================================
# MAIN LOOP
# ================================
for file in os.listdir(VIDEO_FOLDER):
    if not file.lower().endswith((".mp4", ".mov", ".mkv", ".avi", ".flv")):
        continue

    video_path = os.path.join(VIDEO_FOLDER, file)
    audio_path = os.path.join(AUDIO_FOLDER, os.path.splitext(file)[0] + ".mp3")
    enhanced_path = os.path.join(ENHANCED_FOLDER, os.path.splitext(file)[0] + ".mp3")

    print(f"\nProcessing: {file}")

    # STEP 1: Extract audio
    extract_audio(video_path, audio_path)

    # STEP 2: Upload + start processing
    uuid = auphonic_upload_and_process(audio_path)
    if not uuid:
        continue

    # STEP 3: Wait + download enhanced audio
    auphonic_wait_and_download(uuid, enhanced_path)

    # STEP 4: Merge enhanced audio back to MP4
    merge_audio_video(video_path, enhanced_path)

print("\nALL COMPLETED!")
