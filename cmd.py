"""CLI entry point - routes commands to presentation controllers"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from presentation.base import get_controller

# Import all controllers to register them
import presentation.frame
import presentation.timeline
import presentation.video
import presentation.image


def main():
    if len(sys.argv) < 3:
        print("Usage: python cmd.py <controller> <action> [key=value ...]")
        print("\nAvailable controllers:")
        print("  video     - Video download and management")
        print("  frame     - Frame extraction and processing")
        print("  timeline  - Timeline extraction and processing")
        print("  image     - Image tools and processing")
        print("\nExamples:")
        print("  python cmd.py video download url=https://www.youtube.com/watch?v=...")
        print("  python cmd.py frame extract video_id=1 limit=100")
        print("  python cmd.py frame read video_id=1")
        print("  python cmd.py timeline extract video_id=1")
        print("  python cmd.py image tools image_path=./output/frames/frame_1_000001.jpg")
        sys.exit(1)
    
    controller_name = sys.argv[1]
    action_name = sys.argv[2]
    
    # Get controller from registry
    controller = get_controller(controller_name)
    
    if not controller:
        print(f"✗ Error: Unknown controller '{controller_name}'")
        print("Available controllers: frame")
        sys.exit(1)
    
    # Execute command - pass remaining args for parsing
    controller.run_command(action_name, *sys.argv[3:])


if __name__ == '__main__':
    main()
