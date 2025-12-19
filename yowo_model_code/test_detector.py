"""
Utility script for testing, debugging, and monitoring the throwing detector
Use this to verify setup, test components, and debug issues
"""

import sys
from pathlib import Path
import torch
import cv2
import numpy as np
import argparse
import time

# Add project root to path
PROJECT_ROOT = Path(__file__).parent / "YOWOv3"
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.throwing_detector import OptimizedThrowingDetector
from utils.action_counter import ActionTracker


def test_pytorch_cuda():
    """Test PyTorch and CUDA setup"""
    print("\n" + "="*60)
    print("Testing PyTorch & CUDA Setup")
    print("="*60)
    
    print(f"PyTorch Version: {torch.__version__}")
    print(f"CUDA Available: {torch.cuda.is_available()}")
    
    if torch.cuda.is_available():
        print(f"CUDA Version: {torch.version.cuda}")
        print(f"cuDNN Version: {torch.backends.cudnn.version()}")
        print(f"GPU Device: {torch.cuda.get_device_name(0)}")
        print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
        print(f"CUDNN Benchmark: {torch.backends.cudnn.benchmark}")
        print(f"CUDNN Enabled: {torch.backends.cudnn.enabled}")
        
        # Test tensor on GPU
        x = torch.randn(1, 3, 320, 320).cuda()
        print(f"✓ Test tensor created on GPU: {x.device}")
        
        return True
    else:
        print("⚠️  WARNING: CUDA not available! CPU mode will be very slow.")
        return False


def test_detector_loading(config_path: str, checkpoint_path=None):
    """Test detector initialization"""
    print("\n" + "="*60)
    print("Testing Detector Loading")
    print("="*60)
    
    try:
        print(f"Loading detector with config: {config_path}")
        if checkpoint_path:
            print(f"Loading checkpoint: {checkpoint_path}")
        
        detector = OptimizedThrowingDetector(
            config_path=config_path,
            checkpoint_path=checkpoint_path
        )
        
        print("✓ Detector loaded successfully")
        print(f"  Device: {detector.device}")
        print(f"  Mixed Precision (FP16): {detector.use_amp}")
        print(f"  Model: {detector.model.__class__.__name__}")
        
        return detector
    
    except Exception as e:
        print(f"✗ Failed to load detector: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_inference_speed(detector: OptimizedThrowingDetector, num_frames: int = 100):
    """Test inference speed and memory usage"""
    print("\n" + "="*60)
    print(f"Testing Inference Speed ({num_frames} frames)")
    print("="*60)
    
    # Create dummy frames
    img_size = detector.config.get('img_size', 320)
    dummy_frame = np.random.randint(0, 255, (img_size, img_size, 3), dtype=np.uint8)
    
    times = []
    
    print(f"Frame size: {img_size}x{img_size}")
    print(f"Running {num_frames} inference passes...")
    
    for i in range(num_frames):
        start = time.time()
        try:
            _ = detector._process_frame(dummy_frame)
            elapsed = time.time() - start
            times.append(elapsed)
            
            if (i + 1) % 10 == 0:
                avg_time = np.mean(times)
                fps = 1.0 / avg_time
                print(f"  Frame {i+1}/{num_frames}: {avg_time*1000:.1f}ms ({fps:.1f} FPS)")
        
        except Exception as e:
            print(f"✗ Inference failed at frame {i}: {e}")
            return
    
    times = np.array(times)
    print(f"\n✓ Inference Complete:")
    print(f"  Mean Time: {np.mean(times)*1000:.1f}ms")
    print(f"  Median Time: {np.median(times)*1000:.1f}ms")
    print(f"  Min Time: {np.min(times)*1000:.1f}ms")
    print(f"  Max Time: {np.max(times)*1000:.1f}ms")
    print(f"  Mean FPS: {1.0/np.mean(times):.1f}")


def test_tracking():
    """Test action tracking logic"""
    print("\n" + "="*60)
    print("Testing Action Tracking")
    print("="*60)
    
    tracker = ActionTracker(max_age=30, action_threshold=0.5)
    
    # Simulate 5 frames with detections
    print("Simulating 5 frames with detections...")
    
    for frame_id in range(5):
        # Create dummy detections
        detections = np.array([
            [10, 10, 100, 100],      # Person 1
            [150, 20, 250, 150],     # Person 2
            [300, 100, 400, 250],    # Person 3
        ])
        
        # Create dummy confidences (random between 0.4 and 1.0)
        confidences = np.array([0.8, 0.6, 0.9])
        
        result = tracker.update(detections, confidences)
        stats = tracker.get_stats()
        
        print(f"  Frame {frame_id + 1}: Tracked={stats['total_people_detected']} "
              f"Throwing={stats['people_with_throws']} "
              f"Throws={stats['total_throws_counted']}")
    
    print("✓ Tracking test complete")


def test_video_compatibility():
    """Test video reading capability"""
    print("\n" + "="*60)
    print("Testing Video Compatibility")
    print("="*60)
    
    print(f"OpenCV Version: {cv2.__version__}")
    print(f"Supported codecs: mp4, avi, mov, mkv")
    
    # Test codec availability
    try:
        test_video_path = Path("test_video_compat.mp4")
        
        # Try creating a simple test video
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(test_video_path), fourcc, 20.0, (320, 320))
        
        if out.isOpened():
            frame = np.zeros((320, 320, 3), dtype=np.uint8)
            out.write(frame)
            out.release()
            
            print("✓ Video codec (mp4v) available")
            
            # Try reading back
            cap = cv2.VideoCapture(str(test_video_path))
            if cap.isOpened():
                print("✓ Video reading successful")
                cap.release()
            else:
                print("⚠️  Video reading failed")
            
            # Cleanup
            test_video_path.unlink()
        else:
            print("✗ Could not open video writer")
    
    except Exception as e:
        print(f"⚠️  Video test failed: {e}")


def test_memory_usage():
    """Test and report GPU memory usage"""
    print("\n" + "="*60)
    print("Testing GPU Memory Usage")
    print("="*60)
    
    if not torch.cuda.is_available():
        print("CUDA not available - skipping memory test")
        return
    
    # Clear cache
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    
    print("Initial memory state:")
    print(f"  Allocated: {torch.cuda.memory_allocated() / 1e9:.2f} GB")
    print(f"  Reserved: {torch.cuda.memory_reserved() / 1e9:.2f} GB")
    
    try:
        config_path = PROJECT_ROOT / "config/cf2/throwing_rtx3050.yaml"
        detector = OptimizedThrowingDetector(config_path=str(config_path))
        
        print("\nAfter detector initialization:")
        print(f"  Allocated: {torch.cuda.memory_allocated() / 1e9:.2f} GB")
        print(f"  Reserved: {torch.cuda.memory_reserved() / 1e9:.2f} GB")
        
        # Test inference memory
        img_size = detector.config.get('img_size', 320)
        dummy_frame = np.random.randint(0, 255, (img_size, img_size, 3), dtype=np.uint8)
        
        torch.cuda.reset_peak_memory_stats()
        _ = detector._process_frame(dummy_frame)
        
        peak_memory = torch.cuda.max_memory_allocated() / 1e9
        print(f"\nPeak memory during inference: {peak_memory:.2f} GB")
        
        if peak_memory < 3.5:
            print("✓ Memory usage within RTX 3050 limits")
        else:
            print("⚠️  Memory usage may exceed RTX 3050 capacity")
    
    except Exception as e:
        print(f"✗ Memory test failed: {e}")


def main():
    parser = argparse.ArgumentParser(description="Test and debug throwing detector")
    parser.add_argument('--test', type=str, default='all',
                        choices=['all', 'cuda', 'detector', 'speed', 'tracking', 'video', 'memory'],
                        help='Which test to run')
    parser.add_argument('--config', type=str, default='config/cf2/throwing_rtx3050.yaml',
                        help='Path to config file')
    parser.add_argument('--checkpoint', type=str, help='Path to checkpoint')
    parser.add_argument('--frames', type=int, default=100, help='Number of frames for speed test')
    
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("THROWING DETECTOR - TEST SUITE")
    print("="*60)
    
    # Convert config path to absolute
    config_path = PROJECT_ROOT / args.config
    
    detector = None
    
    if args.test in ['all', 'cuda']:
        test_pytorch_cuda()
    
    if args.test in ['all', 'detector']:
        detector = test_detector_loading(str(config_path), args.checkpoint)
    
    if args.test in ['all', 'speed']:
        if detector is None:
            detector = test_detector_loading(str(config_path), args.checkpoint)
        if detector:
            test_inference_speed(detector, args.frames)
    
    if args.test in ['all', 'tracking']:
        test_tracking()
    
    if args.test in ['all', 'video']:
        test_video_compatibility()
    
    if args.test in ['all', 'memory']:
        test_memory_usage()
    
    print("\n" + "="*60)
    print("TEST SUITE COMPLETE")
    print("="*60 + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n✗ Test suite failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
