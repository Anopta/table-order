import { useEffect, useRef, useState } from "react";
import { useAppSelector } from "@/app/hooks";

interface ChatMessage {
  id: number;
  sender: string;
  text: string;
  timestamp: Date;
  isMe: boolean;
  role?: string;
  table?: number;
}

let msgId = 0;

export default function AdminChat({ onClose }: { onClose: () => void }) {
  const storeId = useAppSelector((s) => s.adminAuth.storeId);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [online, setOnline] = useState(0);
  const [connected, setConnected] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  useEffect(() => {
    if (!storeId) return;

    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const ws = new WebSocket(`${protocol}//${window.location.host}/ws/chat/${storeId}`);
    wsRef.current = ws;

    ws.onopen = () => {
      ws.send(JSON.stringify({ type: "join", nickname: "Staff", role: "admin" }));
      setConnected(true);
      setMessages([{ id: ++msgId, sender: "system", text: "Connected - you'll see messages from all tables", timestamp: new Date(), isMe: false }]);
    };

    ws.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data);
        if (data.type === "message") {
          setMessages((prev) => [...prev, {
            id: ++msgId, sender: data.nickname, text: data.text,
            timestamp: new Date(), isMe: false, role: data.role, table: data.table,
          }]);
        } else if (data.type === "join") {
          setMessages((prev) => [...prev, { id: ++msgId, sender: "system", text: `${data.nickname} joined`, timestamp: new Date(), isMe: false }]);
          setOnline(data.online || 1);
        } else if (data.type === "leave") {
          setMessages((prev) => [...prev, { id: ++msgId, sender: "system", text: `${data.nickname} left`, timestamp: new Date(), isMe: false }]);
          setOnline(data.online || 0);
        } else if (data.type === "online") {
          setOnline(data.count);
        }
      } catch { /* ignore */ }
    };

    ws.onclose = () => {
      setConnected(false);
      setMessages((prev) => [...prev, { id: ++msgId, sender: "system", text: "Disconnected", timestamp: new Date(), isMe: false }]);
    };

    return () => { ws.close(); };
  }, [storeId]);

  const sendMessage = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || !wsRef.current) return;
    wsRef.current.send(JSON.stringify({ type: "message", text: input.trim() }));
    setMessages((prev) => [...prev, { id: ++msgId, sender: "You (Staff)", text: input.trim(), timestamp: new Date(), isMe: true }]);
    setInput("");
  };

  return (
    <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4" data-testid="admin-chat">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-lg h-[650px] flex flex-col overflow-hidden">
        <div className="bg-indigo-700 text-white px-4 py-3 flex items-center justify-between shrink-0">
          <div>
            <p className="font-bold">Customer Messages</p>
            <p className="text-xs text-indigo-300">
              {connected ? `${online} online` : "Disconnected"}
              {connected && <span className="ml-2 inline-block w-2 h-2 bg-green-400 rounded-full animate-pulse" />}
            </p>
          </div>
          <button onClick={onClose} className="text-white/70 hover:text-white min-w-[44px] min-h-[44px] flex items-center justify-center text-xl" data-testid="admin-chat-close">X</button>
        </div>

        <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-gray-50">
          {messages.map((msg) =>
            msg.sender === "system" ? (
              <div key={msg.id} className="text-center text-xs text-gray-400 py-1">{msg.text}</div>
            ) : (
              <div key={msg.id} className={`flex flex-col ${msg.isMe ? "items-end" : "items-start"}`}>
                {!msg.isMe && (
                  <span className="text-xs font-semibold mb-0.5 text-blue-600">{msg.sender}</span>
                )}
                <div className={`max-w-[80%] px-4 py-2 rounded-2xl text-sm ${
                  msg.isMe
                    ? "bg-indigo-600 text-white rounded-br-md"
                    : "bg-white text-gray-800 shadow-sm rounded-bl-md"
                }`}>{msg.text}</div>
                <span className="text-[10px] text-gray-400 mt-0.5">
                  {msg.timestamp.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                </span>
              </div>
            )
          )}
          <div ref={messagesEndRef} />
        </div>

        <form onSubmit={sendMessage} className="p-3 bg-white border-t flex gap-2 shrink-0">
          <input type="text" value={input} onChange={(e) => setInput(e.target.value)}
            placeholder="Reply to customers..." className="flex-1 px-4 py-3 bg-gray-100 rounded-xl text-sm"
            maxLength={500} autoFocus data-testid="admin-chat-input" />
          <button type="submit" disabled={!input.trim()}
            className="px-5 py-3 bg-indigo-600 text-white rounded-xl font-semibold disabled:opacity-50 min-h-[44px]"
            data-testid="admin-chat-send">Send</button>
        </form>
      </div>
    </div>
  );
}
