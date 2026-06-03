import { useEffect, useRef, useState } from "react";
import Message, { type Source } from "./Message";

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
  streaming?: boolean;
}

export default function ChatInterface() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const esRef = useRef<EventSource | null>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const send = () => {
    const q = input.trim();
    if (!q || busy) return;
    setInput("");
    setBusy(true);

    const userMsg: ChatMessage = { id: crypto.randomUUID(), role: "user", content: q };
    const aiId = crypto.randomUUID();
    const aiMsg: ChatMessage = { id: aiId, role: "assistant", content: "", streaming: true };
    setMessages((prev) => [...prev, userMsg, aiMsg]);

    const es = new EventSource(`${import.meta.env.VITE_API_URL}/chat?q=${encodeURIComponent(q)}`);
    esRef.current = es;

    es.onmessage = (e) => {
      if (e.data === "[DONE]") {
        es.close();
        setMessages((prev) =>
          prev.map((m) => (m.id === aiId ? { ...m, streaming: false } : m))
        );
        setBusy(false);
        return;
      }
      try {
        const payload = JSON.parse(e.data) as { type: string; content?: string; sources?: Source[] };
        if (payload.type === "text") {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === aiId ? { ...m, content: m.content + (payload.content ?? "") } : m
            )
          );
        } else if (payload.type === "sources") {
          setMessages((prev) =>
            prev.map((m) => (m.id === aiId ? { ...m, sources: payload.sources } : m))
          );
        }
      } catch {
        // ignore parse errors
      }
    };

    es.onerror = () => {
      es.close();
      setBusy(false);
      setMessages((prev) =>
        prev.map((m) =>
          m.id === aiId
            ? { ...m, content: m.content || "Connection error. Is the backend running?", streaming: false }
            : m
        )
      );
    };
  };

  return (
    <div className="flex flex-col h-full bg-gray-900 rounded-xl border border-gray-700 overflow-hidden">
      <div className="px-5 py-4 border-b border-gray-700">
        <h2 className="text-lg font-semibold text-gray-100">Chat with your social data</h2>
        <p className="text-xs text-gray-500 mt-0.5">Powered by gpt-4o-mini · top-8 semantic retrieval</p>
      </div>

      <div className="flex-1 overflow-y-auto p-5 flex flex-col gap-4 min-h-0">
        {messages.length === 0 && (
          <div className="flex-1 flex items-center justify-center text-sm text-gray-600">
            Upload a file on the left, then ask a question
          </div>
        )}
        {messages.map((m) => (
          <Message
            key={m.id}
            role={m.role}
            content={m.content}
            sources={m.sources}
            streaming={m.streaming}
          />
        ))}
        <div ref={bottomRef} />
      </div>

      <div className="px-4 py-3 border-t border-gray-700 flex gap-3">
        <input
          className="flex-1 bg-gray-800 border border-gray-600 rounded-lg px-4 py-2.5 text-sm text-gray-100 placeholder-gray-500 focus:outline-none focus:border-violet-500 transition-colors"
          placeholder="Ask about your posts, tweets, or captions…"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && send()}
          disabled={busy}
        />
        <button
          onClick={send}
          disabled={busy || !input.trim()}
          className="px-4 py-2.5 rounded-lg bg-violet-600 hover:bg-violet-500 disabled:opacity-40 disabled:cursor-not-allowed text-white text-sm font-medium transition-colors"
        >
          Send
        </button>
      </div>
    </div>
  );
}
