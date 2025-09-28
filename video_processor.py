import cv2
import os
from utils import VideoInfo

class VideoProcessor:
    """
    Base class for video processing operations.
    Handles video loading, basic information display, and playback.
    """
    
    def __init__(self, video_path=None):
        """
        Initialize the video processor.
        
        Args:
            video_path (str): Path to the video file
        """
        self.video_path = video_path
        self.cap = None
        self.current_frame_pos = 0
        self.video_info = None
        self.frames = []  # Store frames for processing
        
        if video_path:
            self.load_video(video_path)
    
    def load_video(self, video_path):
        """
        Load a video from the specified path and read its frames.
        
        Args:
            video_path (str): Path to the video file
            
        Returns:
            bool: True if video loaded successfully, False otherwise
        """
        try:
            # Check if file exists
            if not os.path.exists(video_path):
                print(f"Error: Video file '{video_path}' not found.")
                return False
            
            # Initialize video capture
            self.cap = cv2.VideoCapture(video_path)
            self.video_path = video_path
            
            if not self.cap.isOpened():
                print(f"Error: Could not open video file '{video_path}'")
                return False
            
            # Extract video information
            self._extract_video_info()
            
            # Read all frames into memory for processing
            self._read_all_frames()
            
            print(f"Successfully loaded video: {video_path}")
            return True
            
        except Exception as e:
            print(f"Error loading video: {e}")
            return False
    
    def _extract_video_info(self):
        """Extract and store basic video information."""
        if not self.cap:
            return
        
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        duration = frame_count / fps if fps > 0 else 0
        
        self.video_info = VideoInfo(
            resolution=(width, height),
            fps=fps,
            frame_count=frame_count,
            duration=duration,
            video_path=self.video_path
        )
    
    def _read_all_frames(self):
        """Read all frames from the video into memory."""
        if not self.cap:
            return
        
        self.frames = []
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Start from beginning
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            self.frames.append(frame)
        
        self.current_frame_pos = 0
        print(f"Read {len(self.frames)} frames from video.")
    
    def display_info(self):
        """Display basic video information."""
        if not self.video_info:
            print("No video loaded.")
            return
        
        print("\n=== Video Information ===")
        print(f"Resolution: {self.video_info.resolution[0]}x{self.video_info.resolution[1]}")
        print(f"Frame Rate: {self.video_info.fps:.2f} fps")
        print(f"Frame Count: {self.video_info.frame_count}")
        print(f"Duration: {self.video_info.duration:.2f} seconds")
        print(f"Video Path: {self.video_info.video_path}")
    
    def play_video(self, window_name="Video Player"):
        """
        Play the video using OpenCV's video display functionality.
        
        Args:
            window_name (str): Name of the display window
        """
        if not self.frames:
            print("No frames to play.")
            return
        
        print("Playing video... Press 'q' to quit, 'p' to pause, 'r' to rewind")
        
        # Reset to beginning
        self.current_frame_pos = 0
        paused = False
        
        while self.current_frame_pos < len(self.frames):
            if not paused:
                frame = self.frames[self.current_frame_pos]
                cv2.imshow(window_name, frame)
                self.current_frame_pos += 1
            
            # Wait for key press
            key = cv2.waitKey(25) & 0xFF
            
            if key == ord('q'):  # Quit
                break
            elif key == ord('p'):  # Pause/Unpause
                paused = not paused
                print("Paused" if paused else "Resumed")
            elif key == ord('r'):  # Rewind
                self.rewind_video(seconds=5)
                print("Rewound 5 seconds")
        
        cv2.destroyWindow(window_name)
    
    def rewind_video(self, seconds=None):
        """
        Rewind the video by specified seconds or to the beginning.
        
        Args:
            seconds (float): Number of seconds to rewind back. If None, rewind to beginning.
        """
        if not self.frames or not self.video_info:
            print("No video loaded.")
            return
        
        if seconds is None:
            # Rewind to beginning
            self.current_frame_pos = 0
        else:
            # Calculate frames to rewind based on FPS
            frames_to_rewind = int(seconds * self.video_info.fps)
            self.current_frame_pos = max(0, self.current_frame_pos - frames_to_rewind)
        
        print(f"Rewound to frame {self.current_frame_pos}")
    
    def get_frame(self, frame_index=None):
        """
        Get a specific frame or current frame.
        
        Args:
            frame_index (int): Specific frame index. If None, returns current frame.
            
        Returns:
            numpy.ndarray: Frame image
        """
        if not self.frames:
            return None
        
        if frame_index is None:
            frame_index = self.current_frame_pos
        
        if 0 <= frame_index < len(self.frames):
            return self.frames[frame_index].copy()
        else:
            print(f"Frame index {frame_index} out of range.")
            return None
    
    def release(self):
        """Release video resources."""
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()