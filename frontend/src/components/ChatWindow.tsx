import { useEffect, useRef } from "react";
import type { Message } from "../App";
import SuggestionCards from "./SuggestionCards";

type Props = {
  messages: Message[];
  loading: boolean;
  onSuggestion: (text: string) => void;
};

export default function ChatWindow({ messages, loading, onSuggestion }: Props) {
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  if (messages.length === 0) {
    return (
      <main className="chat-window">
        <div className="welcome">
          <h2>How can I help with your clinical documentation?</h2>
          <p>Pick a card to start, or type your question below.</p>
          <SuggestionCards onPick={onSuggestion} />
        </div>
      </main>
    );
  }

  return (
    <main className="chat-window">
      <div className="messages">
        {messages.map((m, i) => (
          <div key={i} className={`bubble ${m.role}`}>
            {m.text}
          </div>
        ))}
        {loading && (
          <div className="bubble assistant typing" aria-label="Thinking">
            <span />
            <span />
            <span />
          </div>
        )}
        <div ref={endRef} />
      </div>
    </main>
  );
}
