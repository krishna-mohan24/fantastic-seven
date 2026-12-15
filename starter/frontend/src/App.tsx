import { type FormEvent, useState } from "react";
import { useChatStream } from "./useChatStream";

export function App() {
  const { messages, busy, error, send, stop } = useChatStream();
  const [input, setInput] = useState("");

  function submit(e: FormEvent) {
    e.preventDefault();
    const text = input.trim();
    if (!text || busy) return;
    setInput("");
    void send(text);
  }

  return (
    <main className="shell">
      <ol className="log" aria-live="polite">
        {messages.length === 0 && <li className="empty">Ask the agent anything to start.</li>}
        {messages.map((m, i) => (
          <li key={i} className={m.role}>
            {m.text || (busy && i === messages.length - 1 ? "…" : "")}
          </li>
        ))}
      </ol>
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
      <form onSubmit={submit} className="composer">
        <label htmlFor="msg" className="sr-only">
          Message
        </label>
        <input id="msg" value={input} onChange={(e) => setInput(e.target.value)} placeholder="Message" autoFocus />
        {busy ? (
          <button type="button" onClick={stop}>
            Stop
          </button>
        ) : (
          <button type="submit">Send</button>
        )}
      </form>
    </main>
  );
}
