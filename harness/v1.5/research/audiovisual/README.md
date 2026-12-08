# Audiovisual workflow
Tool directory: %USERPROFILE%\Documents\Creative-Audiovisual-Tools.
Invoke from harness root:
```powershell
$py="$env:USERPROFILE\Documents\Creative-Audiovisual-Tools\.venv\Scripts\python.exe"
& $py scripts/analyze-video.py "C:\videos\reference.mp4" --out "research/audiovisual/reference-01" --source "Original URL or provenance" --rights "Permitted local study" --model base
```
Open output review.html locally. evidence.json contains hash, metadata, scenes, timestamped transcript and frame paths. transcript.vtt contains captions. Use --model small for higher fidelity when needed; --language es/en when known; --no-audio for visual-only. For dense motion, set --interval 0.1 on a short clip, --max-frames 300. Full video scene detection scans input; long files may take more time/memory. Audio is decoded in RAM. No claim of real-time listening.
Optional authorized acquisition: & $py -m yt_dlp --skip-download --list-subs URL ; where permitted, use available captions or download a permitted video, with --ffmpeg-location pointing to tools/bin. No download test against third-party services performed.
Sources: https://github.com/SYSTRAN/faster-whisper ; https://www.scenedetect.com/docs/latest/ ; https://www.gyan.dev/ffmpeg/builds/ ; https://docs.astral.sh/uv/ ; https://github.com/yt-dlp/yt-dlp .
Tests use original synthetic 12-second fixtures only. First failure preserved: default Spanish voice read English and PyAV API mismatch; corrected with appropriate voice and FFmpeg PCM input. English Base and Spanish Small tested; no claim of general speech accuracy, no real-world reference video analyzed yet.