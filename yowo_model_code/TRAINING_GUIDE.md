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

### Alternative: Using Existing Datasets

You can use public datasets:
- **UCF101**: Action recognition (can extract throwing clips)
- **JHMDB**: Human action with spatial annotations
- **AVA**: Spatio-temporal action with boxes
- **RWF2000**: Real-world footage dataset

---

## 🔧 Step 2: Create Custom Dataset Loader

Create a new file: `YOWOv3/cus_datasets/throwing/load_data.py`

```python
import torch
import cv2
import numpy as np
from pathlib import Path
from torch.utils.data import Dataset

class ThrowingActionDataset(Dataset):
    """Dataset loader for throwing action detection"""
    
    def __init__(self, data_dir, annotations_dir, phase='train', 
                 img_size=320, num_frames=8):
        """
        Args:
            data_dir: Directory with video files
            annotations_dir: Directory with annotation files
            phase: 'train', 'val', or 'test'
            img_size: Input image size
            num_frames: Number of frames for temporal context
        """
        self.data_dir = Path(data_dir)
        self.annotations_dir = Path(annotations_dir)
        self.phase = phase
        self.img_size = img_size
        self.num_frames = num_frames
        
        # Get all video files
        self.videos = sorted(self.data_dir.glob('*.mp4'))
        
        # Split for train/val/test
        split_idx = int(len(self.videos) * 0.7)
        if phase == 'train':
            self.videos = self.videos[:split_idx]
        else:
            self.videos = self.videos[split_idx:]
    
    def __len__(self):
        return len(self.videos)
    
    def __getitem__(self, idx):
        video_path = self.videos[idx]
        ann_path = self.annotations_dir / f"{video_path.stem}.txt"
        
        # Read annotations
        annotations = self._read_annotations(ann_path)
        
        # Extract frames
        clip = self._extract_clip(video_path)  # (T, H, W, C)
        
        # Get bboxes and labels for first frame
        bboxes = self._get_frame_bboxes(annotations, 0)
        labels = self._get_frame_labels(annotations, 0)
        
        return clip, bboxes, labels
    
    def _read_annotations(self, ann_path):
        """Read annotation file"""
        annotations = {}
        with open(ann_path) as f:
            for line in f:
                parts = line.strip().split()
                frame_id = int(parts[0])
                person_id = int(parts[1])
                bbox = list(map(float, parts[2:6]))
                action = int(parts[6])
                
                if frame_id not in annotations:
                    annotations[frame_id] = []
                
                annotations[frame_id].append({
                    'person_id': person_id,
                    'bbox': bbox,
                    'action': action
                })
        
        return annotations
    
    def _extract_clip(self, video_path, start_frame=0):
        """Extract num_frames frames starting from start_frame"""
        cap = cv2.VideoCapture(str(video_path))
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        
        frames = []
        for _ in range(self.num_frames):
            ret, frame = cap.read()
            if not ret:
                # Pad with last frame if video ends
                frame = frames[-1] if frames else np.zeros((self.img_size, self.img_size, 3), dtype=np.uint8)
            
            # Resize to img_size
            frame = cv2.resize(frame, (self.img_size, self.img_size))
            frames.append(frame)
        
        cap.release()
        
        # Stack frames: (T, H, W, C)
        clip = np.stack(frames, axis=0)
        
        # Convert to torch and permute to (C, T, H, W)
        clip = torch.from_numpy(clip).float() / 255.0
        clip = clip.permute(3, 0, 1, 2)
        
        return clip
    
    def _get_frame_bboxes(self, annotations, frame_id):
        """Get bounding boxes for a specific frame"""
        if frame_id not in annotations:
            return torch.zeros((0, 4))
        
        bboxes = [a['bbox'] for a in annotations[frame_id]]
        return torch.tensor(bboxes, dtype=torch.float32)
    
    def _get_frame_labels(self, annotations, frame_id):
        """Get action labels for a specific frame"""
        if frame_id not in annotations:
            return torch.zeros((0, 1))
        
        labels = [[a['action']] for a in annotations[frame_id]]
        return torch.tensor(labels, dtype=torch.float32)
```

---

## 📝 Step 3: Update Configuration

Create: `YOWOv3/config/cf2/throwing_train.yaml`

```yaml
# Training Configuration for Throwing Actions on RTX 3050

# Dataset
dataset: throwing
data_dir: /path/to/your/data/videos
annotations_dir: /path/to/your/data/annotations
num_classes: 1

# Model Architecture (RTX 3050 optimized)
backbone2D: yolov8
backbone3D: mobilenetv2

BACKBONE2D:
  YOLOv8:
    ver: n  # nano for RTX 3050

BACKBONE3D:
  MOBILENETv2:
    width_mult: 0.2  # ultra-lightweight

# Training Hyperparameters
img_size: 320
num_frames: 8
batch_size: 2        # Small for RTX 3050
num_workers: 0       # Minimize overhead
pin_memory: false

# Learning Rate Schedule
lr: 0.00125          # Lower LR for smaller model
weight_decay: 0.0005
lr_decay: 0.1
max_epoch: 100
adjustlr_schedule: [30, 60, 90]

# Optimizer
optimizer: adamw
acc_grad: 1          # No gradient accumulation

# Loss Function
loss: tal
LOSS:
  TAL:
    top_k: 10
    alpha: 0.5
    beta: 6.0
    radius: 2.5
    soft_label: false
    scale_cls_loss: 0.5
    scale_box_loss: 7.5
    scale_dfl_loss: 1.5

# Tracking
max_age: 30
action_threshold: 0.5

# Output
save_folder: weights/throwing_detector_rtx3050/
config_path: config/cf2/throwing_train.yaml

# Optimization
fp16: true           # Mixed precision for RTX 3050
active_checker: false
```

---

## 🚀 Step 4: Start Training

### Before Training

```bash
# Verify GPU is detected
python -c "import torch; print(torch.cuda.is_available())"

# Run tests
python test_detector.py --test all

# Check dataset
cd YOWOv3
python -c "from cus_datasets.throwing.load_data import ThrowingActionDataset; \
ds = ThrowingActionDataset('data/videos', 'data/annotations'); \
print(f'Dataset size: {len(ds)}')"
```

### Start Training

```bash
cd YOWOv3

# Train with RTX 3050 config
python main.py -m train -cf config/cf2/throwing_train.yaml
```

### Monitor Training

In another terminal, monitor GPU:
```bash
watch -n 0.5 nvidia-smi
```

Expected GPU usage:
- Memory: 3.5-3.9 GB (nearly full, which is OK)
- Power: 25-35W
- Temperature: 50-70°C

---

## 📊 Step 5: Training Tips for RTX 3050

### If Getting Out of Memory

**Option 1: Reduce image size**
```yaml
img_size: 256  # from 320
```

**Option 2: Reduce batch size**
```yaml
batch_size: 1  # from 2
```

**Option 3: Reduce temporal window**
```yaml
num_frames: 4  # from 8
```

### For Faster Training

```yaml
# Skip validation during training (add to config)
skip_val: true

# Use fewer worker processes
num_workers: 0  # already minimized
```

### For Better Accuracy

```yaml
# Train longer
max_epoch: 200  # from 100

# More gradual learning rate decay
adjustlr_schedule: [50, 100, 150, 200]

# Data augmentation (if available in your dataset)
augmentation: true
```

---

## 📈 Step 6: Monitor Training Progress

Training logs are saved to: `weights/throwing_detector_rtx3050/logging.txt`

Example log:
```
epoch : 1, update : 10, loss = 2.345
epoch : 1, update : 20, loss = 1.987
epoch : 1, update : 30, loss = 1.654
...
epoch : 2, update : 10, loss = 1.432
```

Expected training curves:
- **Loss should decrease** over epochs
- **May plateau** after 30-40 epochs
- **Large fluctuations** are normal with small batch size

---

## ✅ Step 7: Evaluate Model

After training, evaluate performance:

```bash
# Evaluate on test set
python main.py -m eval -cf config/cf2/throwing_train.yaml
```

### Metrics to Check

- **mAP (mean Average Precision)**: 0.5+ is good
- **Recall**: How many throws detected (higher is better)
- **Precision**: False positive rate (higher is better)

---

## 💾 Step 8: Use Trained Model

### Save Best Checkpoint

Training saves:
- `weights/throwing_detector_rtx3050/epoch_X.pth` (last epoch)
- `weights/throwing_detector_rtx3050/ema_epoch_X.pth` (EMA version, usually better)

Use the EMA checkpoint (better generalization):

```bash
python ../pose.py --video input.mp4 \
  --checkpoint weights/throwing_detector_rtx3050/ema_epoch_100.pth \
  --output output.mp4
```

---

## 🎯 Training Troubleshooting

### Problem: Loss not decreasing
- **Solution**: Check learning rate, may need to reduce to 0.0001
- Check dataset annotations are correct
- Verify bounding boxes are in correct coordinate system

### Problem: GPU out of memory after few epochs
- **Solution**: Reduce batch_size or img_size
- May have memory leak - check PyTorch version

### Problem: Training very slow
- **Solution**: Use `--skip-frames` during validation
- Reduce number of workers
- Check if background processes are running

### Problem: Model converges too fast
- **Solution**: Use lower learning rate
- Add more data augmentation
- Increase max_epoch for more training

---

## 📚 Advanced: Data Augmentation

For better model robustness, add augmentation to dataset loader:

```python
from torchvision import transforms

class ThrowingActionDataset(Dataset):
    def __init__(self, ...):
        # ... existing code ...
        self.transforms = transforms.Compose([
            transforms.RandomRotation(10),
            transforms.ColorJitter(brightness=0.2, contrast=0.2),
            transforms.RandomAffine(degrees=5, translate=(0.1, 0.1)),
        ])
    
    def __getitem__(self, idx):
        # ... get clip, bboxes, labels ...
        
        # Apply augmentation
        if self.phase == 'train':
            clip = self.transforms(clip)
        
        return clip, bboxes, labels
```

---

## 🎓 Training Schedule Example

For a dataset with 200 throwing videos on RTX 3050:

```
Day 1, Hour 1-2: Setup & testing
Day 1, Hour 2-8: Training epoch 1-5 (~1h per epoch)
Day 2, Hour 0-8: Training epoch 6-13
Day 3, Hour 0-8: Training epoch 14-21
Day 4, Hour 0-8: Training epoch 22-29
Day 5, Hour 0-6: Training epoch 30-35
              ↓
        Evaluate model

If performance good:
  ✓ Use trained model for inference

If performance poor:
  → Collect more data
  → Adjust hyperparameters
  → Retrain
```

---

## 📊 Expected Results

After training on throwing action dataset:

| Metric | Expected Value |
|--------|-----------------|
| Training Loss | 0.3-0.5 |
| Validation mAP@0.5 | 0.60-0.75 |
| Recall (throws) | 0.70-0.85 |
| Precision (throws) | 0.75-0.90 |
| FPS on RTX 3050 | 20-25 |

---

## 🚀 Next Steps

1. **Start with small dataset**: 50-100 videos first
2. **Iterate and improve**: Add more data based on failure cases
3. **Optimize**: Fine-tune hyperparameters
4. **Deploy**: Use trained model for inference
5. **Monitor**: Track performance in production

---

## 📞 Common Questions

**Q: How much data do I need?**
A: Minimum 100-200 videos. More data = better performance. Ideal: 1000+

**Q: How long to train?**
A: ~1-2 hours per epoch on RTX 3050. 100 epochs = 4-8 days

**Q: Can I use pre-trained weights?**
A: Yes! The model uses ImageNet pre-trained 2D backbone and Kinetics pre-trained 3D backbone, which speeds up training significantly.

**Q: How do I handle imbalanced data?**
A: Use weighted sampling in DataLoader to give more weight to throwing examples.

**Q: Can I train on CPU?**
A: Very slow (~10x slower), but possible for testing. Not recommended for serious training.

