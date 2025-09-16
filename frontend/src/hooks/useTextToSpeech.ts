import { useState, useRef, useCallback } from 'react';

interface TTSState {
  isPlaying: boolean;
  isSupported: boolean;
  isPaused: boolean;
  currentText: string;
  error: string | null;
}

interface TTSControls {
  speak: (text: string) => void;
  pause: () => void;
  resume: () => void;
  stop: () => void;
  setRate: (rate: number) => void;
  setPitch: (pitch: number) => void;
  setVolume: (volume: number) => void;
}

export const useTextToSpeech = (): TTSState & TTSControls => {
  const [isPlaying, setIsPlaying] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [currentText, setCurrentText] = useState('');
  const [error, setError] = useState<string | null>(null);
  const utteranceRef = useRef<SpeechSynthesisUtterance | null>(null);

  const isSupported = 'speechSynthesis' in window;

  const speak = useCallback((text: string) => {
    if (!isSupported) {
      setError('Text-to-speech is not supported in this browser');
      return;
    }

    // Stop any current speech
    if (utteranceRef.current) {
      speechSynthesis.cancel();
    }

    setError(null);
    setCurrentText(text);
    setIsPaused(false);

    const utterance = new SpeechSynthesisUtterance(text);
    utteranceRef.current = utterance;

    // Set default voice (try to find a good English voice)
    const voices = speechSynthesis.getVoices();
    const englishVoice = voices.find(voice => 
      voice.lang.startsWith('en') && 
      (voice.name.includes('Google') || voice.name.includes('Microsoft') || voice.name.includes('Samantha'))
    );
    
    if (englishVoice) {
      utterance.voice = englishVoice;
    }

    utterance.onstart = () => {
      setIsPlaying(true);
      setIsPaused(false);
    };

    utterance.onend = () => {
      setIsPlaying(false);
      setIsPaused(false);
      setCurrentText('');
    };

    utterance.onerror = (event: SpeechSynthesisErrorEvent) => {
      console.error('TTS error:', event.error);
      setError(`Text-to-speech error: ${event.error}`);
      setIsPlaying(false);
      setIsPaused(false);
    };

    utterance.onpause = () => {
      setIsPaused(true);
    };

    utterance.onresume = () => {
      setIsPaused(false);
    };

    try {
      speechSynthesis.speak(utterance);
    } catch (err) {
      setError('Failed to start text-to-speech');
      setIsPlaying(false);
    }
  }, [isSupported]);

  const pause = useCallback(() => {
    if (speechSynthesis.speaking && !speechSynthesis.paused) {
      speechSynthesis.pause();
      setIsPaused(true);
    }
  }, []);

  const resume = useCallback(() => {
    if (speechSynthesis.paused) {
      speechSynthesis.resume();
      setIsPaused(false);
    }
  }, []);

  const stop = useCallback(() => {
    speechSynthesis.cancel();
    setIsPlaying(false);
    setIsPaused(false);
    setCurrentText('');
  }, []);

  const setRate = useCallback((rate: number) => {
    if (utteranceRef.current) {
      utteranceRef.current.rate = Math.max(0.1, Math.min(10, rate));
    }
  }, []);

  const setPitch = useCallback((pitch: number) => {
    if (utteranceRef.current) {
      utteranceRef.current.pitch = Math.max(0, Math.min(2, pitch));
    }
  }, []);

  const setVolume = useCallback((volume: number) => {
    if (utteranceRef.current) {
      utteranceRef.current.volume = Math.max(0, Math.min(1, volume));
    }
  }, []);

  return {
    isPlaying,
    isSupported,
    isPaused,
    currentText,
    error,
    speak,
    pause,
    resume,
    stop,
    setRate,
    setPitch,
    setVolume,
  };
};