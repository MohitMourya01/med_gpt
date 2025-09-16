import React, { useEffect } from 'react';
import { useVoice } from '../hooks/useVoice';

interface VoiceInputProps {
  onTranscript: (transcript: string) => void;
  onError?: (error: string) => void;
  disabled?: boolean;
  className?: string;
  clearTrigger?: boolean; // Add this to trigger clearing
}

const VoiceInput: React.FC<VoiceInputProps> = ({
  onTranscript,
  onError,
  disabled = false,
  className = '',
  clearTrigger = false,
}) => {
  const {
    isListening,
    isSupported,
    transcript,
    error,
    startListening,
    stopListening,
    clearTranscript,
  } = useVoice();

  // Notify parent when transcript changes
  useEffect(() => {
    if (transcript) {
      onTranscript(transcript);
    }
  }, [transcript, onTranscript]);

  // Notify parent when error occurs
  useEffect(() => {
    if (error) {
      onError?.(error);
    }
  }, [error, onError]);

  // Clear transcript when clearTrigger changes
  useEffect(() => {
    if (clearTrigger) {
      clearTranscript();
    }
  }, [clearTrigger, clearTranscript]);

  const handleVoiceToggle = (e: React.MouseEvent) => {
    e.preventDefault(); // Prevent form submission
    e.stopPropagation(); // Stop event bubbling
    
    if (isListening) {
      stopListening();
    } else {
      clearTranscript();
      startListening();
    }
  };

  // Auto-stop listening when disabled (e.g., when sending message)
  useEffect(() => {
    if (disabled && isListening) {
      stopListening();
    }
  }, [disabled, isListening, stopListening]);

  if (!isSupported) {
    return (
      <button
        type="button"
        disabled
        className={`p-3 bg-gray-600 text-gray-400 rounded-lg cursor-not-allowed ${className}`}
        title="Voice input not supported in this browser"
      >
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
        </svg>
      </button>
    );
  }

  return (
    <div className="relative">
      <button
        type="button"
        onClick={handleVoiceToggle}
        disabled={disabled}
        className={`p-3 rounded-lg transition-all duration-200 ${
          isListening
            ? 'bg-red-600 hover:bg-red-700 text-white animate-pulse'
            : 'bg-blue-600 hover:bg-blue-700 text-white'
        } ${
          disabled
            ? 'opacity-50 cursor-not-allowed'
            : 'hover:scale-105 active:scale-95'
        } ${className}`}
        title={isListening ? 'Click to stop listening (or send message)' : 'Start continuous voice input'}
      >
        {isListening ? (
          <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
            <path d="M6 6h12v12H6z" />
          </svg>
        ) : (
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
          </svg>
        )}
      </button>

      {/* Listening indicator */}
      {isListening && (
        <div className="absolute -top-2 -right-2 w-4 h-4 bg-red-500 rounded-full animate-ping" />
      )}
      
      {/* Continuous listening indicator */}
      {isListening && (
        <div className="absolute -bottom-1 -right-1 w-3 h-3 bg-green-500 rounded-full animate-pulse" title="Continuously listening..." />
      )}

      {/* Transcript preview */}
      {transcript && (
        <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 p-2 bg-gray-800 text-white text-sm rounded-lg shadow-lg z-10 min-w-48 max-w-64">
          <div className="flex items-center justify-between gap-2">
            <span className="truncate flex-1">{transcript}</span>
            <button
              type="button"
              onClick={(e) => {
                e.preventDefault();
                e.stopPropagation();
                clearTranscript();
              }}
              className="text-gray-400 hover:text-white flex-shrink-0 p-1"
              title="Clear transcript"
            >
              <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default VoiceInput;
