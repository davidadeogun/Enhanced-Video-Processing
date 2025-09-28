from collections import namedtuple

# Data structure for video information
VideoInfo = namedtuple('VideoInfo', [
    'resolution', 
    'fps', 
    'frame_count', 
    'duration', 
    'video_path'
])

def validate_video_file(file_path):
    """
    Validate if the file is a supported video format.
    
    Args:
        file_path (str): Path to the video file
        
    Returns:
        bool: True if valid video file, False otherwise
    """
    import os
    
    if not os.path.exists(file_path):
        return False
    
    # Check file extension
    supported_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv'}
    file_ext = os.path.splitext(file_path)[1].lower()
    
    return file_ext in supported_extensions

def print_progress_bar(iteration, total, prefix='', suffix='', length=50, fill='█'):
    """
    Print a progress bar to console.
    
    Args:
        iteration (int): Current iteration
        total (int): Total iterations
        prefix (str): Prefix string
        suffix (str): Suffix string
        length (int): Character length of bar
        fill (str): Bar fill character
    """
    percent = ("{0:.1f}").format(100 * (iteration / float(total)))
    filled_length = int(length * iteration // total)
    bar = fill * filled_length + '-' * (length - filled_length)
    print(f'\r{prefix} |{bar}| {percent}% {suffix}', end='\r')
    
    # Print new line when complete
    if iteration == total:
        print()