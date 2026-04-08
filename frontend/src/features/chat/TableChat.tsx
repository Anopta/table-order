import { useEffect, useRef, useState } from "react";
import { useAppSelector } from "@/app/hooks";

interface ChatMessage {
  id: number;
  sender: string;
  text: string;
  timestamp: Date;
  isMe: boolean;
  role?: string;
}

const SENDER_COLORS: Record<string, string> = {
  admin: "text-red-600 font-bold",
  staff: "text-red-600 font-bold",
  customer: "text-blue-600",
};

let msgId = 0;
type ChatTab = "table" | "restaurant";

export default function TableChat({ onClose }: { onClose: () => void }) {
  const tableNumber = useAppSelector((s) => s.auth.tableNumber);
  const storeId = useAppSelector((s) => s.auth.storeId);
  const [tab, setTab] = useState<ChatTab>("restaurant");
  const [nickname, setNickname] = useState("");
  const [joined, setJoined] = useState(false);

  const [tableMessages, setTableMessages] = useState<ChatMessage[]>([]);
  const [storeMessages, setStoreMessages] = useState<ChatMessage[]>([]);
  const [tableOnline, setTableOnline] = useState(0);
  const [storeOnline, setStoreOnline] = useState(0);
  const [input, setInput] = useState("");

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const tableWsRef = useRef<WebSocket | null>(null);
  const storeWsRef = useRef<WebSocket | null>(null);

  const messages = tab === "table" ? tableMessages : storeMessages;
  const onlineCount = tab === "table" ? tableOnline : storeOnline;
  const activeWs = tab === "table" ? tableWsRef : storeWsRef;
  const activeSetter = tab === "table" ? setTableMessages : setStoreMessages;

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [tableMessages, storeMessages, tab]);

  const addMsg = (setter: React.Dispatch<React.SetStateAction<ChatMessage[]>>, msg: Omit<ChatMessage, "id">) => {
    setter((prev) => [...prev, { ...msg, id: ++msgId }]);
  };

  const connectWs = (
    url: string,
    ref: React.MutableRefObject<WebSocket | null>,
    setter: React.Dispatch<React.SetStateAction<ChatMessage[]>>,
    onlineSetter: React.Dispatch<React.SetStateAction<number>>,
    joinData: Record<string, unknown>,
  ) => {
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const ws = new WebSocket(`${protocol}//${window.location.host}${url}`);
    ref.current = ws;

    ws.onopen = () => {
      ws.send(JSON.stringify({ type: "join", ...joinData }));
    };

    ws.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data);
        if (data.type === "message") {
          addMsg(setter, { sender: data.nickname, text: data.text, timestamp: new Date(), isMe: false, role: data.role });
        } else if (data.type === "join") {
          addMsg(setter, { sender: "system", text: `${data.nickname} joined`, timestamp: new Date(), isMe: false });
          onlineSetter(data.online || 1);
        } else if (data.type === "leave") {
          addMsg(setter, { sender: "system", text: `${data.nickname} left`, timestamp: new Date(), isMe: false });
          onlineSetter(data.online || 0);
        } else if (data.type === "online") {
          onlineSetter(data.count);
        }
      } catch { /* ignore */ }
    };
  };

  const connect = () => {
    if (!nickname.trim()) return;
    setJoined(true);
    connectWs(`/ws/chat/${storeId}/${tableNumber}`, tableWsRef, setTableMessages, setTableOnline, { nickname: nickname.trim() });
    connectWs(`/ws/chat/${storeId}`, storeWsRef, setStoreMessages, setStoreOnline, { nickname: nickname.trim(), role: "customer", table: tableNumber });
    addMsg(setTableMessages, { sender: "system", text: "Connected to Table Chat", timestamp: new Date(), isMe: false });
    addMsg(setStoreMessages, { sender: "system", text: "Ask the restaurant anything!", timestamp: new Date(), isMe: false });
  };

  useEffect(() => () => { tableWsRef.current?.close(); storeWsRef.current?.close(); }, []);

  const sendMessage = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || !activeWs.current) return;
    activeWs.current.send(JSON.stringify({ type: "message", text: input.trim() }));
    addMsg(activeSetter, { sender: "You", text: input.trim(), timestamp: new Date(), isMe: true });
    setInput("");
  };

  return (
    <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4" data-testid="table-chat">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md h-[600px] flex flex-col overflow-hidden">
        <div className="bg-blue-600 text-white px-4 py-3 flex items-center justify-between shrink-0">
          <div>
            <p className="font-bold">{tab === "table" ? `Table ${tableNumber} Chat` : "Restaurant Chat"}</p>
            <p className="text-xs text-blue-200">{onlineCount} online</p>
          </div>
          <button onClick={onClose} className="text-white/70 hover:text-white min-w-[44px] min-h-[44px] flex items-center justify-center text-xl" data-testid="chat-close">X</button>
        </div>

        {joined && (
          <div className="flex border-b shrink-0">
            <button onClick={() => setTab("restaurant")}
              className={`flex-1 py-2.5 text-sm font-medium ${tab === "restaurant" ? "text-blue-600 border-b-2 border-blue-600" : "text-gray-500"}`}
              data-testid="chat-tab-restaurant">
              Restaurant
            </button>
            <button onClick={() => setTab("table")}
              className={`flex-1 py-2.5 text-sm font-medium ${tab === "table" ? "text-blue-600 border-b-2 border-blue-600" : "text-gray-500"}`}
              data-testid="chat-tab-table">
              Table {tableNumber}
            </button>
          </div>
        )}

        {!joined ? (
          <div className="flex-1 flex items-center justify-center p-6">
            <form onSubmit={(e) => { e.preventDefault(); connect(); }} className="w-full space-y-4 text-center">
              <p className="text-lg font-semibold text-gray-800">Join Chat</p>
              <p className="text-sm text-gray-500">Chat with your table or ask the restaurant staff</p>
              <input type="text" value={nickname} onChange={(e) => setNickname(e.target.value)}
                placeholder="Enter your nickname" className="w-full px-4 py-3 border border-gray-300 rounded-xl text-center text-lg"
                maxLength={20} autoFocus data-testid="chat-nickname-input" />
              <button type="submit" disabled={!nickname.trim()}
                className="w-full py-3 bg-blue-600 text-white rounded-xl font-semibold disabled:opacity-50 min-h-[44px]"
                data-testid="chat-join-button">Join</button>
            </form>
          </div>
        ) : (
          <>
            <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-gray-50">
              {messages.map((msg) =>
                msg.sender === "system" ? (
                  <div key={msg.id} className="text-center text-xs text-gray-400 py-1">{msg.text}</div>
                ) : (
                  <div key={msg.id} className={`flex flex-col ${msg.isMe ? "items-end" : "items-start"}`}>
                    {!msg.isMe && (
                      <span className={`text-xs font-semibold mb-0.5 ${SENDER_COLORS[msg.role ?? "customer"]}`}>{msg.sender}</span>
                    )}
                    <div className={`max-w-[75%] px-4 py-2 rounded-2xl text-sm ${
                      msg.isMe ? "bg-blue-600 text-white rounded-br-md"
                        : msg.role === "admin" || msg.role === "staff" ? "bg-red-50 text-gray-800 shadow-sm rounded-bl-md border border-red-200"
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
                placeholder={tab === "restaurant" ? "Ask the restaurant..." : "Message your table..."}
                className="flex-1 px-4 py-3 bg-gray-100 rounded-xl text-sm" maxLength={500} autoFocus data-testid="chat-message-input" />
              <button type="submit" disabled={!input.trim()}
                className="px-5 py-3 bg-blue-600 text-white rounded-xl font-semibold disabled:opacity-50 min-h-[44px]"
                data-testid="chat-send-button">Send</button>
            </form>
          </>
        )}
      </div>
    </div>
  );
}
