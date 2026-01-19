# Quick Training Data Collection Guide

## ✓ Directory Structure Created

Your training directories are ready:
```
data/throwing/
├── train/
│   ├── throwing/        (← Put throwing videos here)
│   └── no_throwing/     (← Put non-throwing videos here)
└── val/
    ├── throwing/        (← Put throwing videos here)
    └── no_throwing/     (← Put non-throwing videos here)
```

## Step 1: Collect Training Videos

Run this command to record throwing action videos:

```bash
python collect_training_data.py --class throwing --output data/throwing/train --duration 30
```

**What to do:**
- When prompted, perform THROWING ACTIONS
- Do different types: overhand, underhand, sidearm
- Vary speed and angle
- Repeat 3-5 times (this creates ~100 seconds of throwing data)

**Example throws:**
- Ball throws
- Disc/frisbee throws  
- Rock throws
- Any throwing motion with your arm

---

## Step 2: Collect Non-Throwing Videos

Run this command to record idle/normal movement:

```bash
python collect_training_data.py --class no_throwing --output data/throwing/train --duration 30
```

**What to do:**
- Just stand naturally
- Do normal arm movements (NOT throwing)
- Walking, gesturing, etc.
- Repeat 3-5 times

---

## Step 3: Create Validation Data (Optional but Recommended)

Repeat Steps 1-2 but save to the `val` folders:

```bash
python collect_training_data.py --class throwing --output data/throwing/val --duration 20
python collect_training_data.py --class no_throwing --output data/throwing/val --duration 20
```

---

## Step 4: Train the Model

After collecting data, train:

```bash
python train_model.py --data-dir data/throwing --epochs 30 --batch-size 2
```

This will:
- Load all your training videos
- Train for 30 epochs (iterations)
- Save the best model to `weights/trained_model.pth`

---

## Step 5: Test Your Trained Model

```bash
python pose.py --webcam --checkpoint weights/trained_model.pth
```

---

## Minimum Requirements

For a working model:
- **At least 10 throwing videos** (10-30 seconds each)
- **At least 10 non-throwing videos** (10-30 seconds each)
- **Total minimum: 3-5 minutes of data**

---

## Tips for Better Results

✓ **Variety is important:**
- Different backgrounds
- Different lighting
- Different body positions
- Different throw speeds

✓ **More data = Better accuracy:**
- 10 videos: ~60% accuracy
- 50 videos: ~80% accuracy  
- 100+ videos: ~95% accuracy

✓ **Quality over quantity:**
- Clear throwing motions
- Good lighting
- Minimal occlusion

---

## Training Time

On CPU:
- 10 videos per class: ~5-10 minutes
- 50 videos per class: ~30-45 minutes
- 100+ videos per class: 1-2 hours

---

## Next Steps

1. Run: `python collect_training_data.py --class throwing --output data/throwing/train --duration 30`
2. Repeat 3 times (do different throws)
3. Run: `python collect_training_data.py --class no_throwing --output data/throwing/train --duration 30`
4. Repeat 3 times (normal movements)
5. Run: `python train_model.py --data-dir data/throwing --epochs 30`
6. Wait for training to complete
7. Test: `python pose.py --webcam --checkpoint weights/trained_model.pth`

Good luck! 🎯
