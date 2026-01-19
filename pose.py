"""
Main Throwing Action Detection & Counting Pipeline
Optimized for RTX 3050 GPU
Usage:
    python pose.py --video input.mp4 --output output.mp4 --checkpoint weights/model.pth
    python pose.py --webcam --duration 30
    python pose.py --image test.jpg
"""

import argparse
import sys
from pathlib import Path

# Add project root to path - now pointing to local YOWOv3
PROJECT_ROOT = Path(__file__).parent / "yowo_model_code" / "YOWOv3"
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.throwing_detector import OptimizedThrowingDetector, print_detection_summary


def main():
    parser = argparse.ArgumentParser(
        description="Throwing Action Detection & Counting - RTX 3050 Optimized",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Detect in video and save output
  python pose.py --video input.mp4 --output output.mp4 --checkpoint weights/model.pth
  
  # Real-time webcam detection
  python pose.py --webcam --duration 60
  
  # Detect in single image
  python pose.py --image test.jpg --checkpoint weights/model.pth
  
  # Custom configuration
  python pose.py --video input.mp4 --config config/cf2/throwing_rtx3050.yaml
        """
    )
    
    # Input options
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument('--video', type=str, help='Path to input video file')
    input_group.add_argument('--image', type=str, help='Path to input image file')
    input_group.add_argument('--webcam', action='store_true', help='Use webcam for real-time detection')
    
    # Model and config
    parser.add_argument('--config', type=str, default='config/cf2/throwing_rtx3050.yaml',
                        help='Path to config YAML file (default: throwing_rtx3050.yaml)')
    parser.add_argument('--checkpoint', type=str, 
                        help='Path to model checkpoint (optional - uses pretrained if not provided)')
    
    # Output options
    parser.add_argument('--output', type=str, help='Path to save output video/image')
    parser.add_argument('--skip-frames', type=int, default=1,
                        help='Process every nth frame (skip-frames=2 processes every 2nd frame)')
    parser.add_argument('--confidence', type=float, default=0.5,
                        help='Confidence threshold for throwing action (0-1)')
    parser.add_argument('--duration', type=int, default=30,
                        help='Duration for webcam capture in seconds')
    
    # Optimization options
    parser.add_argument('--disable-fp16', action='store_true',
                        help='Disable FP16 mixed precision (not recommended for RTX 3050)')
    parser.add_argument('--enable-benchmark', action='store_true', default=True,
                        help='Enable CUDNN benchmark mode (default: True)')
    
    args = parser.parse_args()
    
    # Config path - make it relative to project root
    config_path = PROJECT_ROOT / args.config
    if not config_path.exists():
        print(f"Error: Config file not found: {config_path}")
        sys.exit(1)
    
    print(f"\n{'='*60}")
    print("THROWING ACTION DETECTION - RTX 3050 OPTIMIZED")
    print(f"{'='*60}\n")
    
    # Initialize detector
    print("Loading detector model...")
    detector = OptimizedThrowingDetector(
        config_path=str(config_path),
        checkpoint_path=args.checkpoint
    )
    
    # Configure mixed precision
    if args.disable_fp16:
        detector.use_amp = False
        print("FP16 disabled (not recommended)")
    
    # Override confidence threshold if provided
    if args.confidence != 0.5:
        detector.conf_threshold = args.confidence
        print(f"Confidence threshold set to: {args.confidence}")
    
    print()
    
    # Process based on input type
    if args.video:
        print(f"Processing video: {args.video}")
        
        if not Path(args.video).exists():
            print(f"Error: Video file not found: {args.video}")
            sys.exit(1)
        
        results = detector.detect_video(
            video_path=args.video,
            output_path=args.output,
            skip_frames=args.skip_frames,
            confidence_threshold=args.confidence
        )
        
        print_detection_summary(results)
        
        if args.output:
            print(f"✓ Output video saved to: {args.output}")
    
    elif args.image:
        print(f"Processing image: {args.image}")
        
        if not Path(args.image).exists():
            print(f"Error: Image file not found: {args.image}")
            sys.exit(1)
        
        results = detector.detect_image(image_path=args.image)
        
        print(f"Detections found: {results['detections'].get('total_people', 0)} people")
        print(f"Throws detected: {results['detections'].get('total_throws', 0)}")
        
        if args.output:
            print(f"✓ Output image saved to: {args.output}")
    
    elif args.webcam:
        print(f"Starting real-time webcam detection ({args.duration}s)")
        print("Press 'q' to quit early")
        
        stats = detector.detect_webcam(
            duration_seconds=args.duration,
            output_path=args.output
        )
        
        print(f"\nFinal Statistics:")
        print(f"  Total people detected: {stats['total_people_detected']}")
        print(f"  People throwing: {stats['people_with_throws']}")
        print(f"  Total throws: {stats['total_throws_counted']}")
        
        if args.output:
            print(f"✓ Video saved to: {args.output}")
    
    print(f"\n{'='*60}\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
