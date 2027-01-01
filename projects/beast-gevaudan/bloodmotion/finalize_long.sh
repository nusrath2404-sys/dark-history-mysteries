#!/bin/sh
# Locked final encode + loudness QA for the long-form bloodmotion film.
set -e
FF=/data/user/0/ai.antigem/files/usr/bin/ffmpeg
SRC=/sdcard/Download/Antigem/cache/tmp/long_bm.mp4
OUT=/sdcard/Download/Antigem/projects/beast-gevaudan-bloodmotion/final/beast-gevaudan-long-en-bloodmotion.mp4
mkdir -p "$(dirname "$OUT")"
"$FF" -y -hide_banner -loglevel error -i "$SRC" \
  -c:v libx264 -profile:v high -crf 18 -preset veryfast -pix_fmt yuv420p -threads 4 -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 -ac 2 -aac_coder fast "$OUT"
"$FF" -hide_banner -nostats -i "$OUT" -filter_complex ebur128=peak=true -f null - 2>&1 | tail -14
ffprobe -v error -show_entries format=duration,size:stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,sample_rate,channels -of compact "$OUT"
sha256sum "$OUT"
