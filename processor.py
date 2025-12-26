import os
import subprocess
from faster_whisper import WhisperModel
from datetime import timedelta

model = WhisperModel(
    "base.en",
    device="cpu",
    compute_type="int8"
)

def format_time(seconds):
    td = timedelta(seconds=seconds)
    total = int(td.total_seconds())
    ms = int((seconds - total) * 1000)
    h = total // 3600
    m = (total % 3600) // 60
    s = total % 60
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def process_video(video_path, output_srt):
    work_dir = video_path + "_chunks"
    os.makedirs(work_dir, exist_ok=True)

    # audio ajratish
    subprocess.run([
        "ffmpeg", "-y",
        "-i", video_path,
        "-ac", "1", "-ar", "16000",
        f"{work_dir}/audio.wav"
    ], check=True)

    # bo‘laklash (10 daqiqa)
    subprocess.run([
        "ffmpeg", "-y",
        "-i", f"{work_dir}/audio.wav",
        "-f", "segment",
        "-segment_time", "600",
        f"{work_dir}/part_%03d.wav"
    ], check=True)

    srt_index = 1
    offset = 0.0

    with open(output_srt, "w", encoding="utf-8") as srt:
        for file in sorted(os.listdir(work_dir)):
            if not file.startswith("part_"):
                continue

            segments, _ = model.transcribe(
                os.path.join(work_dir, file),
                beam_size=5
            )

            for seg in segments:
                start = seg.start + offset
                end = seg.end + offset

                srt.write(f"{srt_index}\n")
                srt.write(
                    f"{format_time(start)} --> {format_time(end)}\n"
                )
                srt.write(seg.text.strip() + "\n\n")

                srt_index += 1

            offset += 600
def burn_subtitles(video_path, srt_path, output_video):
    subprocess.run([
        "ffmpeg", "-y",
        "-i", video_path,
        "-vf", f"subtitles={srt_path}",
        "-c:a", "copy",
        output_video
    ], check=True)
