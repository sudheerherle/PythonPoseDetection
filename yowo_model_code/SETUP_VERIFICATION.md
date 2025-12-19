# ✅ Complete Setup Verification Checklist

Use this checklist to verify your throwing detection system is properly installed and configured.

---

## 📦 File Structure Verification

- [x] `pose.py` - Main entry point
- [x] `test_detector.py` - Test suite
- [x] `README.md` - Main documentation
- [x] `QUICKSTART.md` - 5-minute guide
- [x] `README_THROWING_DETECTION.md` - Full documentation
- [x] `IMPLEMENTATION_SUMMARY.md` - Technical summary
- [x] `ARCHITECTURE_DIAGRAMS.md` - System diagrams
- [x] `TRAINING_GUIDE.md` - Training instructions
- [x] `YOWOv3/scripts/throwing_detector.py` - Detection engine
- [x] `YOWOv3/utils/action_counter.py` - Tracking module
- [x] `YOWOv3/config/cf2/throwing_rtx3050.yaml` - RTX 3050 config

---

## 🔧 Environment Setup

### System Requirements
- [ ] Windows 10/11 or Linux
- [ ] NVIDIA RTX 3050 GPU
- [ ] 4GB+ VRAM
- [ ] 8GB+ System RAM
- [ ] Minimum 10GB free disk space

### CUDA & cuDNN
```bash
# Check CUDA
nvidia-smi

# Should show:
# - NVIDIA GeForce RTX 3050
# - CUDA Version: 11.8 or higher
```
- [ ] NVIDIA driver installed
- [ ] CUDA 11.8+ installed
- [ ] cuDNN 8.6+ installed

### Python Environment
```bash
# Activate conda environment
conda activate throwing_detection

# Check Python
python --version  # Should be 3.8+
```
- [ ] Python 3.8+ installed
- [ ] Conda/venv activated
- [ ] `pose_detection` directory is working directory

---

## 🔗 Dependencies Installation

```bash
cd YOWOv3

# Install requirements
pip install -r requirements.txt

# Verify key packages
python -c "import torch, cv2, numpy, yaml; print('✓ Core packages OK')"
```

- [ ] PyTorch installed with CUDA support
- [ ] torchvision installed
- [ ] OpenCV installed
- [ ] NumPy installed
- [ ] PyYAML installed
- [ ] All other requirements installed

---

## 🧪 Quick Tests

### Test 1: GPU Access
```bash
python -c "import torch; print('CUDA Available:', torch.cuda.is_available()); \
print('Device:', torch.cuda.get_device_name(0))"
```
**Expected output**: `True` and `NVIDIA GeForce RTX 3050`

- [ ] GPU detected correctly
- [ ] CUDA is available
- [ ] Device name matches RTX 3050

### Test 2: Detector Loading
```bash
cd ..
python test_detector.py --test detector
```
**Expected**: "✓ Detector loaded successfully"

- [ ] Config file found
- [ ] Model builds without errors
- [ ] Detector initializes on GPU

### Test 3: Inference Speed
```bash
python test_detector.py --test speed --frames 100
```
**Expected**: 15-25 FPS average

- [ ] Inference completes
- [ ] FPS is reasonable (15+ FPS)
- [ ] No memory errors

### Test 4: Full Test Suite
```bash
python test_detector.py --test all
```
**Expected**: All tests pass with ✓ marks

- [ ] CUDA & PyTorch OK
- [ ] Detector loads OK
- [ ] Inference speed OK
- [ ] Tracking logic OK
- [ ] Video codec OK
- [ ] Memory usage acceptable

---

## 🎯 First Run

### Quick Webcam Test
```bash
python pose.py --webcam --duration 30
```

**Expected behavior:**
- Window opens showing webcam
- Green/red boxes appear around people
- Person IDs visible (ID:1, ID:2, etc.)
- Statistics shown at top
- Press 'q' to quit

- [ ] Webcam opens successfully
- [ ] People detected (at least 1)
- [ ] Real-time display works
- [ ] No crashes or errors

### Video Processing Test (if you have sample video)
```bash
python pose.py --video sample.mp4 --output output.mp4
```

**Expected behavior:**
- Processing bar shows progress
- Output video saved
- Statistics printed at end
- Output video playable

- [ ] Video loads successfully
- [ ] Processing completes
- [ ] Output video created
- [ ] Output video playable

---

## 📊 Configuration Verification

### RTX 3050 Config File
Check `YOWOv3/config/cf2/throwing_rtx3050.yaml`:

```yaml
# Should contain:
backbone2D: yolov8      # ✓
backbone3D: mobilenetv2 # ✓
img_size: 320          # ✓ (not 640)
batch_size: 2          # ✓ (not 8+)
fp16: True             # ✓ (mixed precision enabled)
```

- [ ] Image size is 320×320
- [ ] Batch size is 2
- [ ] FP16 is enabled
- [ ] 2D backbone is YOLOv8-nano
- [ ] 3D backbone is lightweight

---

## 🚀 Performance Verification

### Expected Performance on RTX 3050

| Metric | Value | Status |
|--------|-------|--------|
| Memory per frame | ~1.8GB | ✓ Within limit |
| FPS (balanced) | 20-25 | Check: ____ |
| GPU temperature | <70°C | Check: ____ |
| Power usage | 25-35W | Check: ____ |

Check with:
```bash
nvidia-smi -l 1  # Update every second
```

- [ ] GPU memory under 4GB
- [ ] FPS in expected range
- [ ] GPU temperature normal
- [ ] No thermal throttling

---

## 📁 Dataset Preparation (if training)

If planning to train custom model:

```
YOWOv3/data/
├── videos/
│   ├── throw_001.mp4
│   ├── throw_002.mp4
│   └── ...
└── annotations/
    ├── throw_001.txt
    ├── throw_002.txt
    └── ...
```

- [ ] Data directory created
- [ ] Sample videos placed
- [ ] Annotations formatted correctly
- [ ] Read [TRAINING_GUIDE.md](TRAINING_GUIDE.md)

---

## 🔍 Common Issues Checklist

### Issue: "CUDA out of memory"
- [ ] Verified `img_size: 320` in config
- [ ] Verified `batch_size: 2` in config
- [ ] Tried `--skip-frames 2` argument
- [ ] Closed other GPU applications

### Issue: "Cannot find module"
- [ ] Reinstalled requirements: `pip install -r YOWOv3/requirements.txt`
- [ ] Activated correct conda environment
- [ ] Using correct Python path

### Issue: "GPU not detected"
- [ ] Ran `nvidia-smi` - shows GPU
- [ ] Reinstalled PyTorch with CUDA
- [ ] Checked driver with `nvidia-smi`

### Issue: "Very slow processing"
- [ ] Tried `--skip-frames 2` (2x speed)
- [ ] Checked GPU with `nvidia-smi`
- [ ] Closed background applications
- [ ] Verified FPS with `test_detector.py`

---

## 📚 Documentation Review

- [ ] Read [QUICKSTART.md](QUICKSTART.md) - Basic usage
- [ ] Read [README_THROWING_DETECTION.md](README_THROWING_DETECTION.md) - Full docs
- [ ] Reviewed [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Technical details
- [ ] Checked [ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md) - System design
- [ ] Studied [TRAINING_GUIDE.md](TRAINING_GUIDE.md) - Training (if needed)

---

## 🎓 Learning Path Recommendation

**For First-Time Users:**
1. Read [QUICKSTART.md](QUICKSTART.md) (5 min)
2. Run `python pose.py --webcam --duration 30` (5 min)
3. Try `python test_detector.py --test all` (2 min)
4. Process sample video (varies)
5. Read [README_THROWING_DETECTION.md](README_THROWING_DETECTION.md) for details

**For Advanced Users:**
1. Review [ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md)
2. Read [TRAINING_GUIDE.md](TRAINING_GUIDE.md)
3. Prepare custom dataset
4. Modify config and train model

---

## ✅ Final Checklist

Before using in production:

- [ ] All system requirements met
- [ ] All dependencies installed
- [ ] All tests passing (`test_detector.py`)
- [ ] Webcam test successful
- [ ] Video test successful (if applicable)
- [ ] Performance in expected range
- [ ] Configuration verified
- [ ] Documentation reviewed

---

## 🚀 Ready to Use!

If all checkboxes are ticked, your system is ready to use:

```bash
# Start using the detector
python pose.py --video input.mp4 --output output.mp4
```

---

## 📞 Quick Reference Commands

```bash
# Test system
python test_detector.py --test all

# Real-time webcam
python pose.py --webcam --duration 30

# Process video
python pose.py --video input.mp4 --output output.mp4

# Fast processing (skip frames)
python pose.py --video input.mp4 --output output.mp4 --skip-frames 2

# Higher accuracy
python pose.py --video input.mp4 --output output.mp4 --confidence 0.7

# With custom model
python pose.py --video input.mp4 --checkpoint weights/model.pth --output output.mp4

# Monitor GPU
nvidia-smi -l 1

# Check Python packages
pip list | findstr "torch opencv numpy"
```

---

**Status**: ✅ Setup verification checklist complete!

