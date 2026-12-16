import { useEffect, useRef, useState } from "react";
import { Mic, Volume2 } from "lucide-react";
import { Button } from "../../components/ui";
type Recognition = {
  start: () => void;
  abort: () => void;
  onresult: (e: {
    results: ArrayLike<ArrayLike<{ transcript: string }>>;
  }) => void;
  onend: () => void;
  onerror: () => void;
};
type Recognizer = new () => Recognition;
const browser = window as Window & {
  SpeechRecognition?: Recognizer;
  webkitSpeechRecognition?: Recognizer;
};
const Engine = browser.SpeechRecognition ?? browser.webkitSpeechRecognition;
export function Dictate({ write }: { write: (text: string) => void }) {
  const ref = useRef<Recognition | null>(null);
  const [status, set] = useState("");
  useEffect(
    () => () => {
      ref.current?.abort();
      window.speechSynthesis?.cancel();
    },
    [],
  );
  if (!Engine && !window.speechSynthesis) return null;
  function start() {
    if (!Engine) return;
    const recognition = new Engine();
    ref.current = recognition;
    recognition.onresult = (e) => write(e.results[0][0].transcript);
    recognition.onerror = () =>
      set("Voice unavailable. Check microphone permissions.");
    recognition.onend = () =>
      set((previous) => (previous === "Listening…" ? "" : previous));
    set("Listening…");
    try {
      recognition.start();
    } catch {
      set("Unable to start microphone.");
    }
  }
  return (
    <div className="flex gap-2 items-center text-sm text-slate-600">
      {Engine && (
        <Button
          variant="secondary"
          disabled={status === "Listening…"}
          aria-label="Dictate question"
          onClick={start}
        >
          <Mic />
        </Button>
      )}
      <span role="status">
        {status ||
          "Voice support varies by browser (Chrome or Edge recommended). Your browser may process speech remotely. Review text before sending."}
      </span>
    </div>
  );
}
export function ReadAloud({ text }: { text: string }) {
  if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) return null;
  return (
    <Button
      variant="secondary"
      aria-label="Read aloud"
      onClick={() => {
        speechSynthesis.cancel();
        speechSynthesis.speak(new SpeechSynthesisUtterance(text));
      }}
    >
      <Volume2 size={16} />
    </Button>
  );
}
