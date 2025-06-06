#!/usr/bin/env python3
"""
NovaOps Voice Processing Module
Handles voice recording, transcription, and summary generation for meetings
"""

import os
import io
import json
import asyncio
import logging
import wave
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Union

import nextcord
from nextcord.ext import commands

# Add project root to path for imports
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from core.llm import LLMProcessor
from utils.audio_utils import convert_to_wav
from config import Config

# Configure logging
logger = logging.getLogger('novaops.discord.voice_processing')

class WhisperTranscriber:
    """Handles audio transcription using Whisper"""
    
    def __init__(self, config: Config):
        self.config = config
        self.model_path = Path(config.get("whisper", "model_path", fallback="models/whisper-small.en"))
        self.device = config.get("whisper", "device", fallback="cpu")
        self.whisper_loaded = False
        self.whisper_model = None
        self.use_local = config.get_bool("whisper", "use_local", fallback=True)
        
    async def load_model(self):
        """Load the Whisper model"""
        if self.whisper_loaded:
            return
            
        try:
            if self.use_local:
                import whisper
                logger.info(f"Loading Whisper model: {self.model_path}")
                self.whisper_model = whisper.load_model(self.model_path)
                self.whisper_loaded = True
                logger.info("Whisper model loaded successfully")
            else:
                # We'll use OpenAI's Whisper API instead
                logger.info("Using OpenAI Whisper API for transcription")
                self.whisper_loaded = True
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {str(e)}")
            logger.warning("Falling back to OpenAI Whisper API")
            self.use_local = False
            self.whisper_loaded = True
    
    async def transcribe(self, audio_file: Path) -> str:
        """Transcribe audio file"""
        if not self.whisper_loaded:
            await self.load_model()
        
        try:
            if self.use_local:
                logger.info(f"Transcribing {audio_file} using local Whisper model")
                result = self.whisper_model.transcribe(str(audio_file))
                return result["text"]
            else:
                # Use OpenAI's Whisper API
                logger.info(f"Transcribing {audio_file} using OpenAI Whisper API")
                import openai
                from core.brain_integration import NovaOpsBrain
                brain = NovaOpsBrain()
                api_key = brain.api_config.get_api_key("openai")
                
                if not api_key:
                    raise ValueError("OpenAI API key not configured")
                
                openai.api_key = api_key
                
                with open(audio_file, "rb") as audio:
                    result = await openai.Audio.atranscribe("whisper-1", audio)
                    return result["text"]
        except Exception as e:
            logger.error(f"Transcription failed: {str(e)}")
            return f"[Transcription Error: {str(e)}]"


class VoiceProcessingCog(commands.Cog):
    """Handle voice channel recording and transcription"""
    
    def __init__(self, bot):
        self.bot = bot
        self.config = Config()
        self.transcriber = WhisperTranscriber(self.config)
        self.llm_processor = LLMProcessor()
        
        # Recording state
        self.recording_channels = {}  # voice_channel.id -> recording_data
        self.recordings_dir = Path("data/recordings")
        self.recordings_dir.mkdir(exist_ok=True, parents=True)
        self.transcripts_dir = Path("data/transcripts")
        self.transcripts_dir.mkdir(exist_ok=True, parents=True)
        
    @commands.Cog.listener()
    async def on_ready(self):
        """Called when the cog is ready"""
        logger.info("Voice Processing Cog ready")
        
    @commands.command(name="joinvoice")
    async def join_voice(self, ctx):
        """Join the user's voice channel and prepare for recording"""
        if ctx.author.voice is None:
            await ctx.send("❌ You must be in a voice channel to use this command.")
            return
            
        voice_channel = ctx.author.voice.channel
        
        # Check if bot is already in this voice channel
        if voice_channel.id in self.recording_channels:
            await ctx.send(f"✅ Already connected to {voice_channel.name}")
            return
            
        try:
            # Connect to voice channel
            voice_client = await voice_channel.connect()
            
            # Set up recording state
            self.recording_channels[voice_channel.id] = {
                "voice_client": voice_client,
                "is_recording": False,
                "audio_data": [],
                "start_time": None,
                "participants": set()
            }
            
            await ctx.send(f"✅ Connected to {voice_channel.name}")
        except Exception as e:
            logger.error(f"Failed to join voice channel: {str(e)}")
            await ctx.send(f"❌ Failed to join voice channel: {str(e)}")
    
    @commands.command(name="leavevoice")
    async def leave_voice(self, ctx):
        """Leave the voice channel and clean up"""
        if ctx.author.voice is None:
            await ctx.send("❌ You must be in a voice channel to use this command.")
            return
            
        voice_channel = ctx.author.voice.channel
        
        if voice_channel.id not in self.recording_channels:
            await ctx.send("❌ I'm not connected to your voice channel.")
            return
            
        # Stop recording if active
        if self.recording_channels[voice_channel.id]["is_recording"]:
            await self.stop_recording(ctx)
            
        # Disconnect and clean up
        await self.recording_channels[voice_channel.id]["voice_client"].disconnect()
        del self.recording_channels[voice_channel.id]
        
        await ctx.send(f"✅ Disconnected from {voice_channel.name}")
    
    @commands.command(name="record")
    async def start_recording(self, ctx):
        """Start recording the voice channel"""
        if ctx.author.voice is None:
            await ctx.send("❌ You must be in a voice channel to use this command.")
            return
            
        voice_channel = ctx.author.voice.channel
        
        if voice_channel.id not in self.recording_channels:
            await ctx.join_voice(ctx)
        
        if self.recording_channels[voice_channel.id]["is_recording"]:
            await ctx.send("⚠️ Already recording this channel.")
            return
            
        # Start recording
        record_data = self.recording_channels[voice_channel.id]
        record_data["is_recording"] = True
        record_data["audio_data"] = []
        record_data["start_time"] = datetime.now()
        record_data["participants"] = set(m.name for m in voice_channel.members if not m.bot)
            
        # Set up audio sink
        def audio_callback(user, audio_data):
            # Store audio data
            if record_data["is_recording"]:
                record_data["audio_data"].append((user, audio_data))
        
        voice_client = record_data["voice_client"]
        voice_client.listen(audio_callback)
        
        await ctx.send("🔴 Started recording the meeting")
    
    @commands.command(name="stoprecord")
    async def stop_recording(self, ctx):
        """Stop recording and generate transcript"""
        if ctx.author.voice is None:
            await ctx.send("❌ You must be in a voice channel to use this command.")
            return
            
        voice_channel = ctx.author.voice.channel
        
        if voice_channel.id not in self.recording_channels:
            await ctx.send("❌ I'm not connected to your voice channel.")
            return
            
        record_data = self.recording_channels[voice_channel.id]
        
        if not record_data["is_recording"]:
            await ctx.send("⚠️ Not recording this channel.")
            return
        
        # Stop recording
        record_data["is_recording"] = False
        voice_client = record_data["voice_client"]
        voice_client.stop_listening()
        
        # Process recording
        await ctx.send("⏳ Processing recording...")
        
        # Generate recording ID
        channel_name = voice_channel.name.replace(" ", "_").lower()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        recording_id = f"{channel_name}_{timestamp}"
        
        # Save raw audio
        try:
            # Combine all audio data
            combined_audio = await self._combine_audio(record_data["audio_data"])
            
            # Save to WAV file
            recording_path = self.recordings_dir / f"{recording_id}.wav"
            with wave.open(str(recording_path), "wb") as wav_file:
                wav_file.setnchannels(2)  # Stereo
                wav_file.setsampwidth(2)  # 2 bytes (16 bits)
                wav_file.setframerate(48000)  # Discord sampling rate
                wav_file.writeframes(combined_audio)
                
            # Transcribe audio
            await ctx.send("⏳ Transcribing audio... (this may take a while)")
            transcript = await self.transcriber.transcribe(recording_path)
            
            # Save transcript
            transcript_path = self.transcripts_dir / f"{recording_id}.txt"
            with open(transcript_path, "w", encoding="utf-8") as f:
                f.write(transcript)
                
            # Generate meeting summary
            await ctx.send("⏳ Generating meeting summary...")
            summary = await self._generate_summary(transcript, record_data["participants"])
            
            # Save summary
            summary_path = self.transcripts_dir / f"{recording_id}_summary.md"
            with open(summary_path, "w", encoding="utf-8") as f:
                f.write(summary)
                
            # Send summary to channel
            summary_message = f"📝 **Meeting Summary** (Recording ID: {recording_id})\n\n"
            
            # If summary is too long, send as file attachment
            if len(summary) > 1900:
                await ctx.send(summary_message, file=nextcord.File(summary_path))
            else:
                await ctx.send(f"{summary_message}{summary}")
                
            # Also upload full transcript as file
            await ctx.send("📄 Full transcript:", file=nextcord.File(transcript_path))
            
        except Exception as e:
            logger.error(f"Failed to process recording: {str(e)}")
            await ctx.send(f"❌ Failed to process recording: {str(e)}")
    
    async def _combine_audio(self, audio_data):
        """Combine multiple audio streams into a single WAV file"""
        # This is a simplified version - in practice, you'd need more sophisticated audio mixing
        combined = b""
        for user, data in audio_data:
            combined += data
        return combined
    
    async def _generate_summary(self, transcript, participants):
        """Generate a summary of the meeting transcript"""
        try:
            participants_str = ", ".join(participants)
            prompt = f"""
            Please summarize the following meeting transcript. 
            Participants: {participants_str}
            
            Transcript:
            {transcript}
            
            Please provide:
            1. A brief summary (3-5 sentences)
            2. Key discussion points
            3. Action items and who's responsible
            4. Decisions made
            5. Open questions
            
            Format your response in Markdown.
            """
            
            summary = await self.llm_processor.generate_with_fallback(
                prompt, 
                system_prompt="You are an expert meeting summarizer. Extract key information accurately."
            )
            
            return summary
        except Exception as e:
            logger.error(f"Failed to generate summary: {str(e)}")
            return f"Failed to generate summary: {str(e)}\n\nRaw transcript:\n{transcript}"

def setup(bot):
    """Add the cog to the bot"""
    bot.add_cog(VoiceProcessingCog(bot))
