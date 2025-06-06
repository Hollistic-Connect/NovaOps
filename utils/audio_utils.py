"""
NovaOps Audio Utilities
Utilities for audio processing and conversion
"""

import os
import io
import tempfile
from pathlib import Path
import logging
import subprocess
from typing import Optional, Union, List, Tuple

# Configure logging
logger = logging.getLogger('novaops.utils.audio')

def convert_to_wav(
    input_file: Union[str, Path], 
    output_file: Optional[Union[str, Path]] = None, 
    sample_rate: int = 16000, 
    channels: int = 1
) -> Path:
    """
    Convert an audio file to WAV format suitable for transcription.
    
    Args:
        input_file: Path to input audio file
        output_file: Path to output WAV file (optional)
        sample_rate: Sample rate for output (default 16kHz for Whisper)
        channels: Number of audio channels (default 1 for mono)
    
    Returns:
        Path to converted WAV file
    """
    input_path = Path(input_file)
    
    # Generate output filename if not provided
    if output_file is None:
        output_file = input_path.with_suffix('.converted.wav')
    else:
        output_file = Path(output_file)
    
    try:
        # Check if ffmpeg is available
        try:
            subprocess.run(["ffmpeg", "-version"], check=True, capture_output=True)
        except (subprocess.SubprocessError, FileNotFoundError):
            logger.error("ffmpeg not found, audio conversion may not work properly")
            return input_path  # Return original file as fallback
            
        # Convert using ffmpeg
        cmd = [
            "ffmpeg",
            "-i", str(input_path),
            "-ar", str(sample_rate),
            "-ac", str(channels),
            "-c:a", "pcm_s16le",  # 16-bit PCM WAV
            "-y",  # Overwrite output file if exists
            str(output_file)
        ]
        
        logger.debug(f"Running ffmpeg command: {' '.join(cmd)}")
        
        result = subprocess.run(cmd, check=True, capture_output=True)
        logger.debug(f"ffmpeg conversion successful: {output_file}")
        
        return output_file
        
    except Exception as e:
        logger.error(f"Audio conversion failed: {str(e)}")
        return input_path  # Return original file as fallback

def split_audio(
    input_file: Union[str, Path],
    max_duration: int = 30,
    output_dir: Optional[Union[str, Path]] = None
) -> List[Path]:
    """
    Split a long audio file into smaller chunks for easier processing.
    
    Args:
        input_file: Path to input audio file
        max_duration: Maximum duration per chunk in seconds
        output_dir: Directory to save chunks (optional)
    
    Returns:
        List of paths to audio chunks
    """
    input_path = Path(input_file)
    
    # Use temp directory if output_dir not specified
    if output_dir is None:
        output_dir = Path(tempfile.mkdtemp(prefix="novaops_audio_"))
    else:
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True, parents=True)
    
    try:
        # Get audio duration using ffprobe
        cmd = [
            "ffprobe", 
            "-v", "error", 
            "-show_entries", "format=duration", 
            "-of", "default=noprint_wrappers=1:nokey=1", 
            str(input_path)
        ]
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        duration = float(result.stdout.strip())
        
        # If duration is under max_duration, return original file
        if duration <= max_duration:
            return [input_path]
        
        # Calculate number of chunks
        num_chunks = int(duration / max_duration) + (1 if duration % max_duration > 0 else 0)
        chunk_files = []
        
        # Split audio into chunks
        for i in range(num_chunks):
            start_time = i * max_duration
            chunk_file = output_dir / f"{input_path.stem}_chunk{i:03d}{input_path.suffix}"
            
            cmd = [
                "ffmpeg",
                "-i", str(input_path),
                "-ss", str(start_time),
                "-t", str(max_duration),
                "-c", "copy",
                "-y",
                str(chunk_file)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            chunk_files.append(chunk_file)
        
        return chunk_files
        
    except Exception as e:
        logger.error(f"Audio splitting failed: {str(e)}")
        return [input_path]  # Return original file as fallback

def detect_silence(
    audio_file: Union[str, Path],
    min_silence_duration: float = 1.0,
    silence_threshold: int = -30
) -> List[Tuple[float, float]]:
    """
    Detect silent segments in audio file.
    
    Args:
        audio_file: Path to audio file
        min_silence_duration: Minimum silence duration in seconds
        silence_threshold: Silence threshold in dB
        
    Returns:
        List of (start_time, end_time) tuples for silent segments
    """
    try:
        audio_path = Path(audio_file)
        
        # Use ffmpeg with silencedetect filter
        cmd = [
            "ffmpeg",
            "-i", str(audio_path),
            "-af", f"silencedetect=noise={silence_threshold}dB:d={min_silence_duration}",
            "-f", "null",
            "-"
        ]
        
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        
        # Parse output for silence intervals
        silence_segments = []
        silence_start = None
        
        for line in result.stderr.split('\n'):
            if "silence_start" in line:
                silence_start = float(line.split("silence_start: ")[1])
            elif "silence_end" in line and silence_start is not None:
                silence_end = float(line.split("silence_end: ")[1].split(" ")[0])
                silence_segments.append((silence_start, silence_end))
                silence_start = None
        
        return silence_segments
        
    except Exception as e:
        logger.error(f"Silence detection failed: {str(e)}")
        return []
