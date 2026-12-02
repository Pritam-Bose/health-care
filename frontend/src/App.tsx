import { useState } from "react";
import ChatWindow from "./components/ChatWindow";
import ChatInput from "./components/ChatInput";

export type Message = { role: "user" | "assistant"; text: string };

export default function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);

  async function send(text: string) {
    if (!text.trim() || loading) return;

    setMessages((m) => [...m, { role: "user", text }]);
    setLoading(true);

    try {
      const res = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text }),
      });
      if (!res.ok) throw new Error(`Server error ${res.status}`);
      const data = (await res.json()) as { reply: string };
      setMessages((m) => [...m, { role: "assistant", text: data.reply }]);
    } catch (err) {
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          text: `Error: ${(err as Error).message}. Is the backend running on port 8000?`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function clear() {
    setMessages([]);
  }

  return (
    <div className="app">
      <header className="topbar">
        <div>
          <h1>Clinical Documentation Assistant</h1>
          <p>Plain-language help with clinical notes — no diagnosis, no dose changes.</p>
        </div>
        <button className="clear-btn" onClick={clear} disabled={messages.length === 0}>
          Clear conversation
        </button>
      </header>

      <ChatWindow messages={messages} loading={loading} onSuggestion={send} />
      <ChatInput onSend={send} disabled={loading} />
    </div>
  );
}
