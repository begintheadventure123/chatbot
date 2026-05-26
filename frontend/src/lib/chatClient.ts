export type ChatMessage = {
  role: "user" | "assistant" | "system";
  content: string;
};

export async function sendChatMessage(apiBase: string, payload: unknown) {
  const response = await fetch(`${apiBase}/chat`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error(`Chat request failed: ${response.status}`);
  }
  return response.json();
}
