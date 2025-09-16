import React, { useEffect } from 'react';
import { useTextToSpeech } from '../hooks/useTextToSpeech';

interface VoiceOutputProps {
  text: string;
  className?: string;
  autoPlay?: boolean;
}

const VoiceOutput: React.FC<VoiceOutputProps> = ({ text, className = '', autoPlay = false }) => {
  const {
    isPlaying,
    isSupported,
    isPaused,
    error,
    speak,
    pause,
    resume,
    stop,
  } = useTextToSpeech();

  // Effect for autoPlay with debouncing
  useEffect(() => {
    if (autoPlay) {
      const handler = setTimeout(() => {
        stop(); // Stops any previous speech before auto-playing
        speak(text);
      }, 250);

      return () => {
        clearTimeout(handler);
      };
    }
  }, [autoPlay, text, speak, stop]);

  // Combined handler for the single Play/Pause/Resume button
  const handlePlayback = () => {
    if (isPlaying && !isPaused) {
      pause();
    } else if (isPlaying && isPaused) {
      resume();
    } else {
      stop(); // Stops any other speech before playing the current one
      speak(text);
    }
  };

  if (!isSupported) {
    return null;
  }

  return (
    <div className={`relative flex items-center ${className}`}>
      {/* Single, Always-Visible Button */}
      <button
        onClick={handlePlayback}
        className={`p-2 rounded-full transition-colors duration-200 ${
          isPlaying && !isPaused
            ? 'bg-red-600 hover:bg-red-700 text-white'   // State: Playing
            : 'bg-green-600 hover:bg-green-700 text-white' // State: Paused or Idle
        }`}
        title={isPlaying ? (isPaused ? 'Resume' : 'Pause') : 'Play'}
      >
        {isPlaying && !isPaused ? (
          // Show Pause Icon when playing
          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24"><path d="M6 4h4v16H6V4zm8 0h4v16h-4V4z" /></svg>
        ) : (
          // Show Play Icon when paused or idle
          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24"><path d="M8 5v14l11-7z" /></svg>
        )}
      </button>

      {/* Basic error display */}
      {error && (
        <div className="absolute top-full left-0 mt-1 p-2 bg-red-600 text-white text-xs rounded shadow-lg z-10">
          {error}
        </div>
      )}
    </div>
  );
};

export default VoiceOutput;