import cv2
import numpy as np
import os
from video_processor import VideoProcessor

class ObjectHighlighter(VideoProcessor):
    """
    Derived class for object highlighting functionality.
    Inherits from VideoProcessor and adds object selection and highlighting features.
    """
    
    def __init__(self, video_path=None):
        """
        Initialize the object highlighter.
        
        Args:
            video_path (str): Path to the video file
        """
        super().__init__(video_path)
        self.selected_objects = []  # List of selected object regions
        self.highlight_color = (0, 255, 0)  # Green color for highlighting
        self.alpha = 0.3  # Transparency for overlay
    
    def object_selection(self, frame_index=None):
        """
        Play video to specific frame, pause, and allow user to select objects.
        
        Args:
            frame_index (int): Specific frame to pause at. If None, uses current frame.
            
        Returns:
            bool: True if objects were selected, False otherwise
        """
        if not self.frames:
            print("No video loaded.")
            return False
        
        if frame_index is None:
            frame_index = self.current_frame_pos
        
        # Get the frame for object selection
        frame = self.get_frame(frame_index)
        if frame is None:
            print(f"Cannot get frame at index {frame_index}")
            return False
        
        print("\n=== Object Selection ===")
        print("Instructions:")
        print("1. Draw rectangles around objects to select them")
        print("2. Press 'Enter' to confirm selection")
        print("3. Press 'c' to cancel selection")
        print("4. Press 'r' to reset selections")
        
        # Create a copy for selection
        selection_frame = frame.copy()
        temp_objects = []
        
        def mouse_callback(event, x, y, flags, param):
            """Mouse callback for object selection."""
            nonlocal selection_frame, temp_objects
            
            if event == cv2.EVENT_LBUTTONDOWN:
                # Start drawing rectangle
                param['drawing'] = True
                param['ix'], param['iy'] = x, y
                
            elif event == cv2.EVENT_MOUSEMOVE:
                # Update rectangle while dragging
                if param['drawing']:
                    temp_frame = frame.copy()
                    cv2.rectangle(temp_frame, (param['ix'], param['iy']), (x, y), self.highlight_color, 2)
                    
                    # Draw existing selections
                    for obj in temp_objects:
                        cv2.rectangle(temp_frame, (obj[0], obj[1]), (obj[2], obj[3]), self.highlight_color, 2)
                    
                    selection_frame = temp_frame
                    
            elif event == cv2.EVENT_LBUTTONUP:
                # Finish drawing rectangle
                param['drawing'] = False
                if abs(x - param['ix']) > 10 and abs(y - param['iy']) > 10:  # Minimum size
                    # Store rectangle coordinates (x1, y1, x2, y2)
                    x1, y1 = min(param['ix'], x), min(param['iy'], y)
                    x2, y2 = max(param['ix'], x), max(param['iy'], y)
                    temp_objects.append((x1, y1, x2, y2))
                    
                    # Draw the final rectangle
                    cv2.rectangle(selection_frame, (x1, y1), (x2, y2), self.highlight_color, 2)
                    print(f"Selected object {len(temp_objects)}: ({x1}, {y1}) to ({x2}, {y2})")
        
        # Mouse callback parameters
        mouse_params = {'drawing': False, 'ix': -1, 'iy': -1}
        cv2.namedWindow("Object Selection")
        cv2.setMouseCallback("Object Selection", mouse_callback, mouse_params)
        
        while True:
            cv2.imshow("Object Selection", selection_frame)
            key = cv2.waitKey(1) & 0xFF
            
            if key == 13:  # Enter key - confirm selection
                if temp_objects:
                    self.selected_objects = temp_objects
                    print(f"Confirmed {len(self.selected_objects)} objects")
                    break
                else:
                    print("No objects selected.")
                    
            elif key == ord('c'):  # Cancel
                print("Selection cancelled.")
                temp_objects = []
                break
                
            elif key == ord('r'):  # Reset
                temp_objects = []
                selection_frame = frame.copy()
                print("Selections reset.")
        
        cv2.destroyWindow("Object Selection")
        return len(self.selected_objects) > 0
    
    def _apply_highlights(self, frame):
        """
        Apply highlighting to objects in the frame.
        
        Args:
            frame (numpy.ndarray): Input frame
            
        Returns:
            numpy.ndarray: Frame with highlights
        """
        if not self.selected_objects:
            return frame
        
        # Create a transparent overlay
        overlay = frame.copy()
        highlighted_frame = frame.copy()
        
        # Draw highlighted regions
        for obj in self.selected_objects:
            x1, y1, x2, y2 = obj
            cv2.rectangle(overlay, (x1, y1), (x2, y2), self.highlight_color, -1)  # Filled rectangle
        
        # Blend the overlay with the original frame
        cv2.addWeighted(overlay, self.alpha, highlighted_frame, 1 - self.alpha, 0, highlighted_frame)
        
        # Draw bounding box outlines
        for obj in self.selected_objects:
            x1, y1, x2, y2 = obj
            cv2.rectangle(highlighted_frame, (x1, y1), (x2, y2), self.highlight_color, 2)
        
        return highlighted_frame
    
    def play_video(self, window_name="Video with Highlights"):
        """
        Override play_video to display video with highlighted objects.
        
        Args:
            window_name (str): Name of the display window
        """
        if not self.frames:
            print("No frames to play.")
            return
        
        print("Playing video with highlights... Press 'q' to quit, 'p' to pause, 'r' to rewind")
        
        # Reset to beginning
        self.current_frame_pos = 0
        paused = False
        
        while self.current_frame_pos < len(self.frames):
            if not paused:
                frame = self.frames[self.current_frame_pos]
                highlighted_frame = self._apply_highlights(frame)
                cv2.imshow(window_name, highlighted_frame)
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
    
    def save_video_with_highlights(self, output_path, format='MP4'):
        """
        Save the video with highlighted objects.
        
        Args:
            output_path (str): Output file path
            format (str): Video format ('MP4', 'AVI', etc.)
            
        Returns:
            bool: True if video saved successfully, False otherwise
        """
        if not self.frames or not self.video_info:
            print("No video loaded.")
            return False
        
        # Determine codec based on format
        if format.upper() == 'MP4':
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            ext = '.mp4'
        elif format.upper() == 'AVI':
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            ext = '.avi'
        else:
            print(f"Unsupported format: {format}")
            return False
        
        # Ensure correct file extension
        if not output_path.lower().endswith(ext.lower()):
            output_path += ext
        
        # Get video properties
        height, width = self.frames[0].shape[:2]
        fps = self.video_info.fps
        
        # Initialize video writer
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        if not out.isOpened():
            print(f"Error: Could not create video file '{output_path}'")
            return False
        
        print(f"Saving video with highlights to: {output_path}")
        
        # Process and write each frame
        for i, frame in enumerate(self.frames):
            highlighted_frame = self._apply_highlights(frame)
            out.write(highlighted_frame)
            
            # Progress indicator
            if i % 30 == 0:  # Update every ~1 second at 30fps
                progress = (i + 1) / len(self.frames) * 100
                print(f"Progress: {progress:.1f}%")
        
        out.release()
        print(f"Video saved successfully: {output_path}")
        return True
    
    def capture_frame_with_highlights(self, frame_index=None, output_path=None):
        """
        Save a specific frame with highlighted objects.
        
        Args:
            frame_index (int): Frame index to capture. If None, uses current frame.
            output_path (str): Output file path. If None, generates automatic name.
            
        Returns:
            bool: True if frame saved successfully, False otherwise
        """
        if frame_index is None:
            frame_index = self.current_frame_pos
        
        frame = self.get_frame(frame_index)
        if frame is None:
            return False
        
        # Apply highlights
        highlighted_frame = self._apply_highlights(frame)
        
        # Generate output path if not provided
        if output_path is None:
            base_name = os.path.splitext(os.path.basename(self.video_path))[0]
            output_path = f"{base_name}_frame_{frame_index}_highlighted.png"
        
        # Save the frame
        success = cv2.imwrite(output_path, highlighted_frame)
        
        if success:
            print(f"Frame with highlights saved: {output_path}")
        else:
            print(f"Error saving frame: {output_path}")
        
        return success
    
    def set_highlight_color(self, color):
        """
        Set the highlight color.
        
        Args:
            color (tuple): BGR color tuple (blue, green, red)
        """
        self.highlight_color = color
    
    def set_highlight_transparency(self, alpha):
        """
        Set the highlight transparency.
        
        Args:
            alpha (float): Transparency value (0.0 to 1.0)
        """
        self.alpha = max(0.0, min(1.0, alpha))