import os
import random
import subprocess
import argparse

def get_video_files(path):
    if os.path.isfile(path):
        return [path]
    # Searchable types are single-source expandable.
    exts = ['.mp4', '.avi', '.mkv', '.mov', '.m4v']
    return [
        os.path.join(path, f)
        for f in os.listdir(path)
        if os.path.splitext(f)[1].lower() in exts
    ]

def get_video_duration(video_path):
    cmds = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        video_path
    ]
    # Subprocesses are a way to use other programs in tandem with the main. 
    result = subprocess.run(cmds, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        return float(result.stdout.strip())
    except ValueError:
        print(f"Could not get duration for {video_path}.")
        return None

def generate_random_timestamp(duration):
    seconds = random.uniform(0, duration)
    return format_timestamp(seconds)

def format_timestamp(seconds):
    # Extract random second, then convert. 
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = seconds % 60
    return f"{hrs:02}:{mins:02}:{secs:06.3f}"

def take_screenshot_ffmpeg(video_path, timestamp, output_path):
    cmd = [
        "ffmpeg",
        "-ss", timestamp,
        "-i", video_path,
        "-vf", "scale=iw*sar:ih",
        "-frames:v", "1",
        "-q:v", "2",
        "-y",
        output_path
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    args = parser.parse_args()

    # Check if "shts" exists, and place res inside.
    output_folder = "shts"
    os.makedirs(output_folder, exist_ok=True)

    video_files = get_video_files(args.path)
    if not video_files:
        print("No video files found.")
        return

    video_path = random.choice(video_files)

    duration = get_video_duration(video_path)
    if duration is None or duration < 1:
        return

    timestamp = generate_random_timestamp(duration)
    base_name = os.path.splitext(os.path.basename(video_path))[0]
    output_file = os.path.join(
        output_folder,
        f"screenshot_{base_name}_{timestamp.replace(':', '-')}.png"
    )

    take_screenshot_ffmpeg(video_path, timestamp, output_file)

if __name__ == "__main__":
    main()
