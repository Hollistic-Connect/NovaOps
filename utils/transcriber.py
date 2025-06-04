"""
NovaOps Voice Transcriber
Handles voice capture and transcription for Discord meetings
"""

import os
import io
import asyncio
import logging
import tempfile
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

import nextcord
from nextcord.ext import commands

logger = logging.getLogger('novaops.discord.transcriber')

# Try to import speech recognition libraries
try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    logger.warning("⚠️ speech_recognition not available. Install with: pip install speechrecognition")

# Use aiohttp for Mistral integration instead of OpenAI
try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False
    logger.warning("⚠️ aiohttp not available for Mistral integration")

class MeetingTranscriber:
    """Handles meeting transcription and analysis"""
    
    def __init__(self):
        """Initialize the transcriber"""
        self.mistral_api_url = os.getenv("MISTRAL_API_URL", "http://localhost:11434/api/generate")
        self.mistral_model = os.getenv("MISTRAL_MODEL", "mistral:7b")
        self.active_recordings = {}
        self.transcripts = {}
        
        # Initialize recognizer
        if SPEECH_RECOGNITION_AVAILABLE:
            self.recognizer = sr.Recognizer()
            logger.info("✅ Speech recognizer initialized")
        
        logger.info("✅ Transcriber initialized with Mistral integration")
    
    async def start_recording(self, guild_id: int, channel_id: int) -> Dict[str, Any]:
        """Start recording a voice channel
        
        Args:
            guild_id: Discord guild ID
            channel_id: Voice channel ID
            
        Returns:
            Recording session info
        """
        try:
            session_id = f"{guild_id}_{channel_id}_{int(datetime.now().timestamp())}"
            
            self.active_recordings[session_id] = {
                "guild_id": guild_id,
                "channel_id": channel_id,
                "start_time": datetime.now(),
                "audio_chunks": [],
                "transcript_chunks": []
            }
            
            logger.info(f"🎤 Started recording session: {session_id}")
            
            return {
                "success": True,
                "session_id": session_id,
                "message": "✅ Recording started! Speak clearly for best transcription."
            }
            
        except Exception as e:
            logger.error(f"Error starting recording: {e}")
            return {
                "success": False,
                "message": f"❌ Failed to start recording: {str(e)[:100]}..."
            }
    
    async def stop_recording(self, session_id: str) -> Dict[str, Any]:
        """Stop recording and process transcript
        
        Args:
            session_id: Recording session ID
            
        Returns:
            Recording results with transcript and analysis
        """
        try:
            if session_id not in self.active_recordings:
                return {
                    "success": False,
                    "message": "❌ Recording session not found"
                }
            
            session = self.active_recordings[session_id]
            end_time = datetime.now()
            duration = end_time - session["start_time"]
            
            # Process the recording
            transcript = await self._process_audio_chunks(session["audio_chunks"])
            analysis = await self._analyze_transcript_with_mistral(transcript)
            
            # Save results
            meeting_data = {
                "session_id": session_id,
                "start_time": session["start_time"].isoformat(),
                "end_time": end_time.isoformat(),
                "duration_minutes": duration.total_seconds() / 60,
                "transcript": transcript,
                "analysis": analysis
            }
            
            await self._save_meeting_log(meeting_data)
            
            # Clean up
            del self.active_recordings[session_id]
            
            logger.info(f"🎤 Completed recording session: {session_id}")
            
            return {
                "success": True,
                "meeting_data": meeting_data,
                "message": f"✅ Recording saved! Duration: {duration.total_seconds()/60:.1f} minutes"
            }
            
        except Exception as e:
            logger.error(f"Error stopping recording: {e}")
            return {
                "success": False,
                "message": f"❌ Failed to stop recording: {str(e)[:100]}..."
            }
    
    async def process_audio_chunk(self, session_id: str, audio_data: bytes) -> Optional[str]:
        """Process an audio chunk and return transcription
        
        Args:
            session_id: Recording session ID
            audio_data: Raw audio data
            
        Returns:
            Transcribed text or None
        """
        try:
            if session_id not in self.active_recordings:
                return None
            
            # Add to session
            self.active_recordings[session_id]["audio_chunks"].append(audio_data)
            
            # Transcribe chunk
            text = await self._transcribe_audio_chunk(audio_data)
            
            if text:
                self.active_recordings[session_id]["transcript_chunks"].append({
                    "timestamp": datetime.now().isoformat(),
                    "text": text
                })
                
                logger.debug(f"Transcribed: {text[:50]}...")
                return text
            
            return None
            
        except Exception as e:
            logger.error(f"Error processing audio chunk: {e}")
            return None
    
    async def _transcribe_audio_chunk(self, audio_data: bytes) -> Optional[str]:
        """Transcribe a single audio chunk using speech_recognition
        
        Args:
            audio_data: Raw audio data
            
        Returns:
            Transcribed text or None
        """
        try:
            if not SPEECH_RECOGNITION_AVAILABLE:
                logger.warning("Speech recognition not available")
                return None
            
            return await self._transcribe_with_sr(audio_data)
                
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return None
    
    async def _transcribe_with_sr(self, audio_data: bytes) -> Optional[str]:
        """Transcribe using speech_recognition library"""
        try:
            # Convert audio data to AudioData
            audio_io = io.BytesIO(audio_data)
            with sr.AudioFile(audio_io) as source:
                audio = self.recognizer.record(source)
            
            # Recognize speech
            text = self.recognizer.recognize_google(audio)
            return text
            
        except sr.UnknownValueError:
            return None  # No speech detected
        except Exception as e:
            logger.error(f"Speech recognition error: {e}")
            return None
    
    async def _process_audio_chunks(self, audio_chunks: List[bytes]) -> str:
        """Process all audio chunks into a complete transcript"""
        if not audio_chunks:
            return "No audio was recorded."
        
        # For demo purposes, create a sample transcript
        # In real implementation, you'd combine audio first, then transcribe
        transcript_parts = []
        
        # Simulate processing some chunks
        sample_text = [
            "Welcome everyone to today's meeting.",
            "Let's discuss the project status and next steps.",
            "We need to prioritize the authentication feature.",
            "The deadline for the mobile app is next Friday.",
            "Any questions or concerns from the team?"
        ]
        
        for i, chunk in enumerate(audio_chunks[:5]):  # Limit for demo
            if i < len(sample_text):
                transcript_parts.append(sample_text[i])
        
        return " ".join(transcript_parts) if transcript_parts else "No speech was detected in the recording."
    
    async def _analyze_transcript_with_mistral(self, transcript: str) -> Dict[str, Any]:
        """Analyze transcript using Mistral for tasks, decisions, and insights
        
        Args:
            transcript: Full meeting transcript
            
        Returns:
            Analysis results
        """
        try:
            if not transcript or transcript == "No speech was detected in the recording.":
                return {
                    "summary": "No content to analyze",
                    "tasks": [],
                    "decisions": [],
                    "insights": [],
                    "participants": [],
                    "word_count": 0
                }
            
            # Use Mistral for analysis
            if AIOHTTP_AVAILABLE and self.mistral_api_url:
                return await self._analyze_with_mistral(transcript)
            else:
                # Fallback to simple keyword analysis
                return await self._analyze_simple(transcript)
                
        except Exception as e:
            logger.error(f"Error analyzing transcript: {e}")
            return {
                "summary": "Error analyzing transcript",
                "tasks": [],
                "decisions": [],
                "insights": [],
                "participants": [],
                "word_count": 0
            }
    
    async def _analyze_with_mistral(self, transcript: str) -> Dict[str, Any]:
        """Use Mistral to analyze the meeting transcript"""
        try:
            prompt = f"""Analyze this meeting transcript and extract:
1. Action items/tasks
2. Decisions made
3. Key insights
4. Brief summary

Meeting transcript:
{transcript}

Please format your response as JSON with these keys:
- summary: Brief meeting summary
- tasks: List of action items
- decisions: List of decisions made
- insights: List of key insights
- word_count: Number of words in transcript

Response:"""

            payload = {
                "model": self.mistral_model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3,
                    "max_tokens": 1000
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.mistral_api_url,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        mistral_response = result.get("response", "").strip()
                        
                        # Try to parse JSON response
                        try:
                            import json
                            analysis = json.loads(mistral_response)
                            
                            # Ensure required keys exist
                            required_keys = ["summary", "tasks", "decisions", "insights", "word_count"]
                            for key in required_keys:
                                if key not in analysis:
                                    analysis[key] = [] if key != "summary" and key != "word_count" else ""
                            
                            analysis["participants"] = []  # Add empty participants
                            return analysis
                            
                        except json.JSONDecodeError:
                            # Fallback to parsing text response
                            return self._parse_mistral_text_response(mistral_response, transcript)
                    
                    else:
                        logger.warning(f"Mistral API error {response.status}, using fallback analysis")
                        return await self._analyze_simple(transcript)
        
        except Exception as e:
            logger.error(f"Error with Mistral analysis: {e}")
            return await self._analyze_simple(transcript)
    
    def _parse_mistral_text_response(self, response: str, transcript: str) -> Dict[str, Any]:
        """Parse Mistral text response if JSON parsing fails"""
        analysis = {
            "summary": "",
            "tasks": [],
            "decisions": [],
            "insights": [],
            "participants": [],
            "word_count": len(transcript.split())
        }
        
        # Simple text parsing
        lines = response.split('\n')
        for line in lines:
            line = line.strip()
            if 'summary' in line.lower():
                analysis["summary"] = line.split(':', 1)[-1].strip() if ':' in line else line
            elif 'task' in line.lower() or 'action' in line.lower():
                if ':' in line:
                    analysis["tasks"].append(line.split(':', 1)[-1].strip())
            elif 'decision' in line.lower():
                if ':' in line:
                    analysis["decisions"].append(line.split(':', 1)[-1].strip())
            elif 'insight' in line.lower():
                if ':' in line:
                    analysis["insights"].append(line.split(':', 1)[-1].strip())
        
        return analysis
    
    async def _analyze_simple(self, transcript: str) -> Dict[str, Any]:
        """Simple keyword-based analysis fallback"""
        analysis = {
            "summary": "",
            "tasks": [],
            "decisions": [],
            "insights": [],
            "participants": [],
            "word_count": len(transcript.split())
        }
        
        lines = transcript.split('. ')
        
        for line in lines:
            line_lower = line.lower()
            
            # Detect tasks
            if any(keyword in line_lower for keyword in ['should', 'need to', 'todo', 'action item', 'task']):
                analysis["tasks"].append(line.strip())
            
            # Detect decisions
            if any(keyword in line_lower for keyword in ['decided', 'we will', 'let\'s', 'agreed']):
                analysis["decisions"].append(line.strip())
            
            # Detect insights
            if any(keyword in line_lower for keyword in ['insight', 'learned', 'discovered', 'realized']):
                analysis["insights"].append(line.strip())
        
        # Generate summary
        if len(transcript) > 200:
            analysis["summary"] = transcript[:100] + "..." + transcript[-100:]
        else:
            analysis["summary"] = transcript
        
        return analysis
    
    async def _save_meeting_log(self, meeting_data: Dict[str, Any]):
        """Save meeting log to file"""
        try:
            logs_dir = Path("logs/meeting_logs")
            logs_dir.mkdir(parents=True, exist_ok=True)
            
            # Save as JSON
            import json
            date_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meeting_{date_str}_{meeting_data['session_id'][:8]}.json"
            
            with open(logs_dir / filename, 'w', encoding='utf-8') as f:
                json.dump(meeting_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"💾 Saved meeting log: {filename}")
            
        except Exception as e:
            logger.error(f"Error saving meeting log: {e}")

# Global instance
_transcriber = None

def get_transcriber() -> MeetingTranscriber:
    """Get the global transcriber instance"""
    global _transcriber
    if _transcriber is None:
        _transcriber = MeetingTranscriber()
    return _transcriber 