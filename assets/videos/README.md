# Hero background video

`hero-network-*` is an original looping animation (a slow, dark red network of nodes and links) rendered for this site with `tools/render-hero-video.py`. It contains no third-party footage, so there is no outside license or attribution to keep.

| File | Size | Used for |
| --- | --- | --- |
| hero-network-1280.webm / .mp4 | 1280x720, 12 s loop, no audio | Screens wider than 768px |
| hero-network-854.webm / .mp4 | 854x480, 12 s loop, no audio | Phones and small tablets |
| hero-network-poster.webp / .jpg | First frame | Shown before the video plays, and instead of it for reduced-motion, data-saver and no-JS visitors |

To change the look, edit the colors or layers in the script, then re-render and re-encode:

```bash
python3 tools/render-hero-video.py /tmp/frames --w 1280 --h 720
ffmpeg -framerate 24 -i /tmp/frames/frame_%04d.png -c:v libvpx-vp9 -b:v 0 -crf 40 -row-mt 1 -pix_fmt yuv420p -an hero-network-1280.webm
ffmpeg -framerate 24 -i /tmp/frames/frame_%04d.png -c:v libx264 -preset veryslow -crf 28 -pix_fmt yuv420p -movflags +faststart -an hero-network-1280.mp4
```

For the 854 files add `-vf scale=854:480:flags=lanczos`. The poster is frame 0.
