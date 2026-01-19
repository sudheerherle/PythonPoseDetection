# Training Setup Guide for Throwing Action Detection

## Problem
The model is untrained and outputs random predictions. The confidence values don't reflect actual accuracy.

## Solution: Train the Model

### Step 1: Prepare Training Data

You have two options:

#### Option A: Use Existing Dataset (Recommended)
The project supports these datasets:
- **UCF Sports** - Contains throwing action videos
- **RWF-2000** - Violence detection (includes throwing)
- **JHMDB** - Action recognition dataset

#### Option B: Collect Your Own Data (Quick Start)

Create a dataset structure:
```
data/throwing/
├── train/
│   ├── throwing/          # Videos/frames with throwing action
│   └── no_throwing/       # Videos/frames without throwing
└── val/
    ├── throwing/
    └── no_throwing/
```

### Step 2: Create Training Data Collection Script

Run this script to record training videos:

```bash
python collect_training_data.py --output data/throwing/train --class throwing --duration 30
python collect_training_data.py --output data/throwing/train --class no_throwing --duration 30
```

### Step 3: Train the Model

```bash
python YOWOv3/scripts/train.py \
    --config YOWOv3/config/cf2/throwing_rtx3050.yaml \
    --data-root data/throwing \
    --epochs 50 \
    --batch-size 2
```

### Step 4: Use Trained Model

Once trained, update the config:
```yaml
pretrain_path: weights/throwing_detector_rtx3050/best.pth
```

Then run inference:
```bash
python pose.py --webcam --checkpoint weights/throwing_detector_rtx3050/best.pth
```

## Minimum Training Requirements

For a working throwing detector, you need:
- **Minimum 100 videos** with throwing actions (10-30 seconds each)
- **Minimum 100 videos** without throwing (background/idle poses)
- **Various angles** and **lighting conditions**
- **Different people** and **body types**

## Quick Training with Synthetic Data

If you don't have real data, use this script to augment training:

```bash
python augment_training_data.py --input-videos data/raw --output data/throwing --augmentations 5
```

## Training Tips

1. **Start with 10 epochs** to test setup
2. **Monitor loss curves** - training loss should decrease
3. **Use data augmentation** - flip, rotate, brightness changes
4. **Validate frequently** - check accuracy on test set
5. **Increase data** - more data = better accuracy
6. **Different body poses** - throwing variations (overhand, underhand, sidearm)

## Expected Results After Training

- **Untrained model**: 90% false positive rate
- **50 videos training**: 60% accuracy
- **200+ videos training**: 85%+ accuracy
- **500+ videos training**: 95%+ accuracy

## For Quick Testing Without Training

Use a lower confidence threshold temporarily:
```yaml
conf_threshold: 0.5  # Be aware this gives false positives
```

But this is NOT recommended for production use.

## Resources

- [UCF Sports Dataset](https://www.crcv.ucf.edu/data/UCF_Sports_Action.php)
- [RWF-2000 Dataset](https://www.kaggle.com/datasets/atulyakumar98/rwf2000-real-world-fights)
- Training best practices in TRAINING_GUIDE.md
