# 🎬 Automated Video Audio Enhancer

A Python automation script that batch-processes video files to produce studio-quality audio. It extracts audio from video files, enhances it using the [Auphonic API](https://auphonic.com/), and merges it back into the video using FFmpeg.

## 🚀 Features
* **Batch Processing:** Automatically detects and processes all videos in a specific input folder.
* **Audio Extraction:** Uses FFmpeg to strip raw audio from video files.
* **AI Enhancement:** Uploads audio to Auphonic for noise reduction, leveling, and normalization.
* **Smart Merging:** Re-combines the polished audio with the original video without re-encoding the video stream (saves quality).
* **Jingle Removal logic:** Includes logic to handle Auphonic intros/outros based on video length.

## 🛠️ Prerequisites

1.  **Python 3.x**
2.  **FFmpeg:** Must be installed and added to your system's PATH.
    * *Windows:* `winget install ffmpeg`
    * *Mac:* `brew install ffmpeg`
    * *Linux:* `sudo apt install ffmpeg`
3.  **Auphonic Account:** You need an API key from [Auphonic](https://auphonic.com/account/).

## 📦 Installation

1.  Clone this repository:
    ```bash
    git clone [https://github.com/Elsaghir1/video-audio-enhancer.git](https://github.com/Elsaghir1/video-audio-enhancer.git)
    cd video-audio-enhancer
    ```

2.  Install the required Python library:
    ```bash
    pip install requests
    ```

## ⚙️ Configuration

1.  Open the script file.
2.  Replace the `AUPHONIC_API_KEY` variable with your actual API key.
    * *Security Note: It is recommended to use Environment Variables to keep your key safe.*
3.  Ensure your directory structure looks like this (create these folders if they don't exist):

    ```text
    /project-root
      ├── videos/             <-- Put your raw videos here
      ├── extracted_audio/    <-- (Temp) Stores raw MP3s
      ├── enhanced_audio/     <-- (Temp) Stores processed MP3s
      ├── output_videos/      <-- Final result appears here
      └── main.py             <-- The script
    ```

## 🏃 Usage

1.  Place your video files (`.mp4`, `.mov`, `.mkv`) inside the `videos` folder.
2.  Run the script:
    ```bash
    python main.py
    ```
3.  The script will print the status of each step. Once finished, find your enhanced videos in the `output_videos` folder.

## 📝 logic Note
The script currently contains specific logic to skip the first 6.35 seconds of the enhanced audio if the video is longer than 30 seconds. This is designed to remove the default Intro/Jingle added by certain Auphonic presets. You can modify the `merge_audio_video` function to change this behavior.
