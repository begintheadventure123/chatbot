import { FormEvent, useState } from "react";
import { sendChatMessage, type ChatMessage } from "../lib/chatClient";

type Props = {
  apiBase: string;
  onShowOnMap?: (ids: string[]) => void;
};

export function ChatWidget({ apiBase, onShowOnMap }: Props) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [sessionId, setSessionId] = useState<string | undefined>();
  const [conversationState, setConversationState] = useState<Record<string, unknown> | undefined>();
  const [loading, setLoading] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const content = input.trim();
    if (!content) return;
    const nextMessages = [...messages, { role: "user" as const, content }];
    setMessages(nextMessages);
    setInput("");
    setLoading(true);
    try {
      const response = await sendChatMessage(apiBase, {
        session_id: sessionId,
        messages: nextMessages,
        metadata: { language: "en", conversation_state: conversationState },
      });
      setSessionId(response.session_id);
      setConversationState(response.metadata.conversation_state as Record<string, unknown>);
      setMessages([...nextMessages, { role: "assistant", content: response.answer }]);
    } finally {
      setLoading(false);
    }
  }

  const latestAssistant = [...messages].reverse().find((message) => message.role === "assistant");

  return (
    <section className="chat">
      <div className="messages">
        {messages.map((message, index) => (
          <div key={`${message.role}-${index}`} className={`message ${message.role}`}>
            {message.content}
          </div>
        ))}
        {!messages.length && <div className="empty">Ask a dashboard question to begin.</div>}
      </div>
      {latestAssistant && conversationState?.pending_action && (
        <button
          className="map-button"
          onClick={() => {
            const action = conversationState.pending_action as { result_ids?: string[] };
            onShowOnMap?.(action.result_ids || []);
          }}
        >
          View results on map
        </button>
      )}
      <form onSubmit={submit} className="composer">
        <input value={input} onChange={(event) => setInput(event.target.value)} placeholder="Ask about dashboard data..." />
        <button disabled={loading}>{loading ? "Sending..." : "Send"}</button>
      </form>
    </section>
  );
}
