import cv2
import os
from object_highlighter import ObjectHighlighter

def main():
    """
    Main function to demonstrate the video processing and object highlighting functionality.
    """

    
    #video path
    video_path = "compressed_video.mp4"  
    
    # Check if video file exists
    if not os.path.exists(video_path):
        print(f"Video file '{video_path}' not found.")
        print("Please update the 'video_path' variable in main.py with your video file path.")
        return
    
    # Create object highlighter instance
    highlighter = ObjectHighlighter(video_path)
    
    # Display video information
    highlighter.display_info()
    
    # Object selection at frame 50 (you can change this)
    print("\n--- Object Selection ---")
    selection_frame = 50
    highlighter.object_selection(frame_index=selection_frame)
    
    # Play video with highlights
    print("\n--- Playing Video with Highlights ---")
    highlighter.play_video()
    
    # Save video with highlights
    print("\n--- Saving Video with Highlights ---")
    output_video_path = "output_video_with_highlights"
    highlighter.save_video_with_highlights(output_video_path, format='MP4')
    
    # Capture a specific frame with highlights
    print("\n--- Capturing Frame with Highlights ---")
    highlighter.capture_frame_with_highlights(frame_index=selection_frame)
    
    # Clean up
    highlighter.release()
    print("\n=== Program completed ===")

if __name__ == "__main__":
    main()