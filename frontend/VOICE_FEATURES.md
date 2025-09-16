# Voice Features Documentation

## Overview
The Medical Chatbot now includes comprehensive voice functionality that allows users to interact with the system using speech instead of typing, and hear AI responses read aloud.

## Features

### 🎤 Voice Input (Speech-to-Text)
- **Microphone Button**: Click the microphone icon in the chat input to start voice recording
- **Real-time Transcription**: See your speech converted to text in real-time
- **Auto-stop**: Recording automatically stops when you finish speaking
- **Error Handling**: Clear error messages if voice recognition fails
- **Browser Support**: Works on modern browsers with Web Speech API support

### 🔊 Voice Output (Text-to-Speech)
- **Speaker Button**: Click the speaker icon on AI responses to hear them read aloud
- **Playback Controls**: Play, pause, and stop voice output as needed
- **Natural Voices**: Uses high-quality text-to-speech voices
- **Hover Controls**: Voice controls appear when you hover over AI messages
- **Visual Indicators**: Shows when audio is playing with animated indicators

### ⚙️ Voice Settings
- **Speech Rate**: Adjust how fast the AI speaks (0.5x to 2.0x)
- **Pitch**: Control the voice pitch (0.0 to 2.0)
- **Volume**: Set the audio volume (0% to 100%)
- **Real-time Preview**: Changes apply immediately to current speech

## How to Use

### Voice Input
1. Click the microphone icon in the chat input field
2. Allow microphone permissions when prompted by your browser
3. Speak clearly and wait for the speech to be converted to text
4. The transcribed text will appear in the input field
5. Click "Send" to send the message

### Voice Output
1. Look for the speaker icon on AI responses
2. Click the speaker icon to start playback
3. Use the pause/play button to control playback
4. Click the stop button to end playback

### Voice Settings
1. Click the "Voice Settings" button in the chat header
2. Adjust the sliders for rate, pitch, and volume
3. Changes apply immediately to any new speech
4. Close the settings modal when done

## Browser Compatibility

### Supported Browsers
- **Chrome**: Full support for both speech recognition and text-to-speech
- **Edge**: Full support for both features
- **Safari**: Text-to-speech supported, speech recognition limited
- **Firefox**: Text-to-speech supported, speech recognition limited

### Requirements
- Modern browser with Web Speech API support
- Microphone access for voice input
- Audio output for voice playback
- HTTPS connection (required for microphone access)

## Technical Implementation

### Voice Input Hook (`useVoice.ts`)
- Manages speech recognition state
- Handles microphone permissions
- Provides real-time transcription
- Error handling and cleanup

### Voice Output Hook (`useTextToSpeech.ts`)
- Manages text-to-speech synthesis
- Voice selection and configuration
- Playback controls (play, pause, stop)
- Error handling and state management

### Components
- **VoiceInput**: Microphone button with transcription display
- **VoiceOutput**: Speaker button with playback controls
- **VoiceSettings**: Modal for configuring voice parameters

## Troubleshooting

### Common Issues

#### "Speech recognition not supported"
- Ensure you're using a supported browser
- Check that you're on HTTPS (required for microphone access)
- Try refreshing the page

#### "Microphone access denied"
- Check browser permissions for microphone access
- Look for the microphone icon in your browser's address bar
- Click to allow microphone access

#### "No sound from text-to-speech"
- Check your system volume
- Ensure audio is not muted
- Try adjusting the volume in Voice Settings

#### "Poor speech recognition accuracy"
- Speak clearly and at a moderate pace
- Reduce background noise
- Ensure good microphone quality
- Try speaking closer to the microphone

### Browser-Specific Notes

#### Chrome
- Best support for both features
- Automatic voice selection
- Good accuracy for speech recognition

#### Safari
- Limited speech recognition support
- Good text-to-speech quality
- May require manual voice selection

#### Firefox
- Limited speech recognition support
- Good text-to-speech quality
- May need to enable experimental features

## Future Enhancements

- [ ] Voice command shortcuts
- [ ] Multiple language support
- [ ] Voice activity detection
- [ ] Custom voice training
- [ ] Offline voice processing
- [ ] Voice message recording
- [ ] Voice-based navigation

## Security & Privacy

- Voice data is processed locally in the browser
- No voice recordings are stored or transmitted
- Speech recognition uses browser's built-in APIs
- Text-to-speech is generated locally
- All voice features respect user privacy settings
