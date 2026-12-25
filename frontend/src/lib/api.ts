const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export interface Source {
  file: string;
  page: number;
  file_url?: string;
  snippet?: string;
}

export interface ChatResponse {
  answer: string;
  sources: Source[];
  model: string;
}

export async function fetchChatSessions(token: string) {
  const response = await fetch(`${API_URL}/api/chat/sessions`, {
    headers: { "Authorization": `Bearer ${token}` },
  });

  if (!response.ok) throw new Error("Failed to fetch sessions");
  return response.json();
}

export async function fetchChatHistory(sessionId: string, token: string) {
  const response = await fetch(`${API_URL}/api/chat/history?session_id=${encodeURIComponent(sessionId)}`, {
    headers: { "Authorization": `Bearer ${token}` },
  });

  if (!response.ok) throw new Error("Failed to fetch chat history");
  return response.json();
}

export async function uploadPdf(file: File, token: string) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_URL}/api/upload`, {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${token}`,
    },
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Failed to upload PDF");
  }
  return response.json();
}

export async function streamMessage(
  message: string,
  sessionId: string, // <-- Yahan comma lagaya gaya hai
  onChunk: (text: string) => void,
  onSources: (sources: Source[]) => void,
  onError: (error: string) => void,
  onComplete: () => void,
  signal?: AbortSignal,
  token?: string
) {
  try {
    const response = await fetch(`${API_URL}/api/chat/stream`, {
      method: "POST",
      headers: { 
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token}`
      },
      body: JSON.stringify({ message, session_id: sessionId }),
      signal, 
    });

    if (!response.ok) throw new Error("Failed to stream response");

    const reader = response.body?.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader!.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop() || "";

      for (const line of lines) {
        if (!line.trim()) continue;
        try {
          const data = JSON.parse(line);
          if (data.type === "text") onChunk(data.content);
          else if (data.type === "sources") onSources(data.content);
        } catch (e) {
          console.error("Error parsing stream line:", e);
        }
      }
    }
    onComplete();
  } catch (error: any) {
    if (error.name === "AbortError") {
      console.log("Stream aborted by user");
      onComplete(); 
    } else {
      onError(error.message);
    }
  }
}


export interface DocumentInfo {
  id: number;
  filename: string;
  file_url: string;
}

export async function fetchDocuments(token: string): Promise<DocumentInfo[]> {
  const response = await fetch(`${API_URL}/api/documents`, {
    headers: { "Authorization": `Bearer ${token}` },
  });
  if (!response.ok) throw new Error("Failed to fetch documents");
  return response.json();
}

export async function deleteDocument(docId: number, token: string) {
  const response = await fetch(`${API_URL}/api/documents/${docId}`, {
    method: "DELETE",
    headers: { "Authorization": `Bearer ${token}` },
  });
  if (!response.ok) throw new Error("Failed to delete document");
  return response.json();
}

export async function deleteChatSession(sessionId: string, token: string) {
  const response = await fetch(`${API_URL}/api/chat/sessions/${encodeURIComponent(sessionId)}`, {
    method: "DELETE",
    headers: { "Authorization": `Bearer ${token}` },
  });

  if (!response.ok) throw new Error("Failed to delete chat session");
  return response.json();
}