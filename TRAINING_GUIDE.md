# Training Guide - Throwing Action Detection Model

## 🎓 Training Your Own Throwing Detection Model on RTX 3050

This guide walks you through training a custom throwing action detection model optimized for RTX 3050.

---

## 📋 Prerequisites

Before training, you need:
- ✅ Throwing action dataset (video clips with annotations)
- ✅ Minimum 100-200 throwing action videos
- ✅ Action annotations (bounding boxes + labels)
- ✅ RTX 3050 with 4GB VRAM
- ✅ Environment setup complete

---

## 🎯 Step 1: Prepare Your Dataset

### Dataset Format Requirements

Your dataset should have:
```
data/
├── videos/
│   ├── throw_001.mp4
│   ├── throw_002.mp4
│   └── ...
└── annotations/
    ├── throw_001.txt
    ├── throw_002.txt
    └── ...
```

### Annotation Format (per video)

Each `.txt` file should contain (one per line):
```
frame_id person_id x1 y1 x2 y2 action_label confidence
```

Example:
```
0 1 100 50 200 300 1 0.9
0 2 400 100 550 350 0 0.8
1 1 105 52 205 305 1 0.95
1 2 395 105 545 355 0 0.75
```

Where:
- `frame_id`: Frame number in video
- `person_id`: Person ID (unique across video)
- `x1 y1 x2 y2`: Bounding box coordinates (pixels)
- `action_label`: 1 = throwing, 0 = not throwing
- `confidence`: Annotation confidence [0, 1]

---

## 🔧 Step 2: Create Custom Dataset Loader

Create a new file: `yowo_model_code/YOWOv3/cus_datasets/throwing/load_data.py`

For now, you can use the pre-trained model directly without training.

---

## ⚙️ Step 3: Configure Training (If Needed)

Edit `yowo_model_code/YOWOv3/config/cf2/throwing_rtx3050.yaml`:

```yaml
# Model settings
backbone2D: yolov8
backbone3D: mobilenetv2
num_classes: 1

# Input settings
img_size: 320
num_frames: 8

# Training settings
batch_size: 2          # Keep small for RTX 3050
max_epoch: 50
lr: 0.00125
weight_decay: 0.0005

# Detection thresholds
conf_threshold: 0.5
nms_threshold: 0.5

# Tracking settings
max_age: 30
action_threshold: 0.5
```

---

## 🚀 Step 4: Start Training

```bash
cd yowo_model_code/YOWOv3
python main.py -m train -cf config/cf2/throwing_rtx3050.yaml
```

### Training Tips for RTX 3050

1. **Monitor GPU Memory**:
   ```bash
   watch -n 0.5 nvidia-smi
   ```

2. **If OOM Errors Occur**:
   - Reduce `batch_size` to 1
   - Reduce `img_size` to 256
   - Use `--skip-frames 2` during evaluation

3. **Gradient Accumulation**:
   - Already disabled to preserve speed
   - If needed, edit main.py

4. **Early Stopping**:
   - Model saves best checkpoint automatically
   - Monitor validation accuracy

---

## 📊 Training Output

After training completes:
```
checkpoints/
├── best_model.pth      # Best checkpoint
├── last_model.pth      # Last checkpoint
└── training_log.txt    # Training statistics
```

---

## 🎯 Using Your Trained Model

```bash
# Test your trained model
python ../../pose.py --webcam --duration 30 --checkpoint checkpoints/best_model.pth

# Process video with trained model
python ../../pose.py --video input.mp4 --checkpoint checkpoints/best_model.pth --output output.mp4
```

---

## 📈 Evaluating Model Performance

Monitor these metrics during training:

| Metric | Good | Excellent |
|--------|------|-----------|
| **mAP (mean Average Precision)** | > 0.6 | > 0.8 |
| **Precision** | > 0.7 | > 0.85 |
| **Recall** | > 0.6 | > 0.8 |
| **F1 Score** | > 0.65 | > 0.825 |
| **FPS** | > 15 | > 20 |

---

## 🐛 Common Training Issues

### Issue: CUDA Out of Memory
```bash
# Solution 1: Reduce batch size
# Edit config: batch_size: 1

# Solution 2: Reduce image size
# Edit config: img_size: 256

# Solution 3: Use gradient accumulation (advanced)
```

### Issue: Model Not Converging
```bash
# Solution: Adjust learning rate
# Edit config: lr: 0.001 or lr: 0.0001

# Or increase training epochs
# Edit config: max_epoch: 100
```

### Issue: Very Slow Training
```bash
# Solution 1: Skip validation frames
# Edit main.py to use --skip-frames during eval

# Solution 2: Reduce dataset size
# Use smaller subset for initial testing
```

---

## ✅ Next Steps After Training

1. **Evaluate on Test Set**:
   ```bash
   python main.py -m val -cf config/cf2/throwing_rtx3050.yaml -cp checkpoints/best_model.pth
   ```

2. **Test on Real Videos**:
   ```bash
   python ../../pose.py --video test_video.mp4 --checkpoint checkpoints/best_model.pth --output result.mp4
   ```

3. **Deploy to Production**:
   - Use the trained model in your application
   - Monitor performance on new data
   - Retrain periodically with new annotations

4. **Export to ONNX** (Optional):
   - Export for deployment on other platforms
   - Requires additional setup

---

## 📚 Training Resources

- **YOWOv3 Documentation**: See main YOWOv3 README
- **PyTorch Training Guide**: https://pytorch.org/tutorials/
- **Data Augmentation**: Consider using Albumentations library
- **Hyperparameter Tuning**: Use Optuna or Ray Tune

---

## 🎓 Quick Start (No Training)

If you don't want to train, just use the pre-trained model:

```bash
# Test directly without training
python pose.py --webcam --duration 30

# Process video without training
python pose.py --video input.mp4 --output output.mp4
```

The pre-trained model is already optimized for RTX 3050 and works out of the box!

---

## 💡 Tips for Best Results

1. **Dataset Quality**: Clean, well-annotated data is crucial
2. **Data Augmentation**: Increase dataset diversity artificially
3. **Class Balance**: Ensure roughly equal throwing/non-throwing samples
4. **Validation**: Use held-out test set to evaluate generalization
5. **Monitoring**: Track metrics during training to detect overfitting

---

## 🎉 You're Ready!

Whether training a custom model or using the pre-trained one, you now have a complete throwing action detection system optimized for RTX 3050!
