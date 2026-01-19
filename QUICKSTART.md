# Quick Start Guide - Throwing Action Detection

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies
```bash
cd yowo_model_code/YOWOv3
pip install -r requirements.txt
```

### Step 2: Test on Sample Video
```bash
# If you have a video file
python ../../pose.py --video sample.mp4 --output output.mp4

# Or use webcam for live testing
python ../../pose.py --webcam --duration 30
```

### Step 3: Check Results
- Output video will be saved with:
  - ✅ Bounding boxes around people
  - ✅ Tracking IDs (consistent across frames)
  - ✅ Throw counts per person
  - ✅ Real-time statistics

---

## 📋 Common Commands

### Video Processing
```bash
# Basic video detection
python pose.py --video input.mp4 --output output.mp4

# Faster processing (skip frames)
python pose.py --video input.mp4 --output output.mp4 --skip-frames 2

# Higher accuracy threshold
python pose.py --video input.mp4 --output output.mp4 --confidence 0.7

# With custom model checkpoint
python pose.py --video input.mp4 --checkpoint weights/my_model.pth
```

### Webcam (Real-time)
```bash
# 30 seconds of webcam
python pose.py --webcam --duration 30

# Save webcam output
python pose.py --webcam --duration 60 --output webcam_recording.mp4

# Quit anytime by pressing 'q'
```

### Single Image
```bash
python pose.py --image photo.jpg --checkpoint weights/my_model.pth
```

---

## 🎯 Output Interpretation

### Video Output
Each frame shows:
```
Frame Statistics at top: "Frame: 150 | People: 3 | Throws: 5"

For each person:
  ┌─────────────────────────────────┐
  │ ID:2 Throws:3 Conf:0.94          │  ← Green box = not throwing
  │                                 │
  │     (Person bounding box)       │
  │                                 │
  └─────────────────────────────────┘
```

Color coding:
- 🟩 **Green box**: Person detected, not throwing currently
- 🟥 **Red box**: Person detected with throwing action
- **ID**: Persistent person identifier across frames
- **Throws**: Total throw count for this person
- **Conf**: Detection confidence (0.0 to 1.0)

### Console Output After Processing
```
============================================================
THROWING ACTION DETECTION SUMMARY
============================================================
Video: input.mp4
Total Frames: 1000
Processing Time: 45.23s
Average FPS: 22.10

RESULTS:
  Total People Detected: 8
  People Throwing: 3
  Total Throws Counted: 12
============================================================
```

---

## 💾 Important Paths

```
PythonPoseDetection/
├── pose.py                          # Main entry point
├── README_THROWING_DETECTION.md    # Full documentation
├── QUICKSTART.md                   # This file
└── yowo_model_code/
    └── YOWOv3/
        ├── config/cf2/
        │   └── throwing_rtx3050.yaml   # RTX 3050 config
        ├── scripts/
        │   └── throwing_detector.py    # Detection engine
        ├── utils/
        │   └── action_counter.py       # Tracking & counting
        └── weights/
            └── model_checkpoint/       # Trained models go here
```

---

## 🔍 Configuration

### For Faster Processing
Edit `yowo_model_code/YOWOv3/config/cf2/throwing_rtx3050.yaml`:
```yaml
img_size: 256              # Reduce from 320
batch_size: 1              # Reduce from 2
conf_threshold: 0.3        # Lower threshold
```

### For Higher Accuracy
Edit `yowo_model_code/YOWOv3/config/cf2/throwing_rtx3050.yaml`:
```yaml
img_size: 384              # Increase from 320
conf_threshold: 0.7        # Higher threshold
num_frames: 16             # More context
```

---

## ❌ Troubleshooting

| Problem | Solution |
|---------|----------|
| `CUDA out of memory` | Use `--skip-frames 2` or reduce `img_size` in config |
| `Cannot find model` | Ensure checkpoint path is correct or omit for pretrained |
| `Very slow processing` | Use `--skip-frames 2` or lower `confidence` threshold |
| `Module not found` | Reinstall requirements: `pip install -r yowo_model_code/YOWOv3/requirements.txt` |
| `Webcam not opening` | Check device permissions, try `python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"` |

---

## 📊 Performance on RTX 3050

| Mode | FPS | Memory | Quality |
|------|-----|--------|---------|
| Balanced (default) | 20-25 | ~1.8GB | Good |
| Fast (`--skip-frames 2`) | 40-50 | ~1.2GB | Fair |
| Accurate (`--confidence 0.7`) | 15-20 | ~1.8GB | Excellent |

---

## 🎓 Next Steps

1. **Train on Custom Data**: See full README for training instructions
2. **Optimize Further**: Adjust config parameters for your use case
3. **Integrate into Apps**: Use the detector in your own Python applications
4. **Export to ONNX**: Convert model for deployment

---

## 📞 Tips & Tricks

### Batch Process Multiple Videos
```bash
for video in videos/*.mp4; do
    python pose.py --video "$video" --output "output/${video%.mp4}_detected.mp4"
done
```

### Monitor GPU Usage
In another terminal:
```bash
watch -n 0.5 nvidia-smi
```

### Profile Performance
```bash
python -m cProfile -s cumtime pose.py --video input.mp4 | head -20
```

---

## 🎯 What's Next?

- Check full documentation: `README_THROWING_DETECTION.md`
- Review config options: `yowo_model_code/YOWOv3/config/cf2/throwing_rtx3050.yaml`
- Explore detection module: `yowo_model_code/YOWOv3/scripts/throwing_detector.py`
- Train custom model: See full README for training guide
