from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
import uuid
import os
from processor import process_video

app = FastAPI()

@app.post("/upload")
async def upload_video(file: UploadFile = File(...)):
    video_id = str(uuid.uuid4())
    video_path = f"uploads/{video_id}.mp4"
    output_srt = f"outputs/{video_id}.srt"

    with open(video_path, "wb") as f:
        f.write(await file.read())

    process_video(video_path, output_srt)

    return FileResponse(
        output_srt,
        media_type="application/x-subrip",
        filename="subtitles.srt"
    )
@app.post("/upload-video")
async def upload_video_with_subtitles(file: UploadFile = File(...)):
    video_id = str(uuid.uuid4())
    video_path = f"uploads/{video_id}.mp4"
    srt_path = f"outputs/{video_id}.srt"
    output_video = f"outputs/{video_id}_subtitled.mp4"

    with open(video_path, "wb") as f:
        f.write(await file.read())

    process_video(video_path, srt_path)
    from processor import burn_subtitles
    burn_subtitles(video_path, srt_path, output_video)

    return FileResponse(
        output_video,
        media_type="video/mp4",
        filename="subtitled_video.mp4"
    )
