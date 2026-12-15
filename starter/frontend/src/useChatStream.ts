import { useRef, useState } from "react";

export type Message = { role: "user" | "assistant"; text: string };

/** Streams /api/chat (server-sent events over POST). The UI/UX Engineer may replace this with CopilotKit. */
export function useChatStream() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const thread = useRef<string | null>(null);
  const abort = useRef<AbortController | null>(null);

  const append = (text: string) =>
    setMessages((m) => [...m.slice(0, -1), { role: "assistant", text: m[m.length - 1].text + text }]);

  async function send(text: string) {
    setError(null);
    setBusy(true);
    setMessages((m) => [...m, { role: "user", text }, { role: "assistant", text: "" }]);
    abort.current = new AbortController();
    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, thread_id: thread.current }),
        signal: abort.current.signal,
      });
      if (!res.ok || !res.body) throw new Error(`Request failed (${res.status})`);
      const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
      let buffer = "";
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += value;
        const frames = buffer.split("\n\n");
        buffer = frames.pop() ?? "";
        for (const frame of frames) {
          const data = frame.split("\n").find((l) => l.startsWith("data: "));
          if (!data) continue;
          const event = JSON.parse(data.slice(6));
          if (event.thread_id) thread.current = event.thread_id;
          else if (event.type === "token") append(event.text);
          else if (event.type === "error") setError(event.message);
        }
      }
    } catch (e) {
      if ((e as Error).name !== "AbortError") setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  const stop = () => abort.current?.abort();
  return { messages, busy, error, send, stop };
}
