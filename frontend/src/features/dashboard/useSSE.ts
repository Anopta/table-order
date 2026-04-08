import { useEffect, useRef, useCallback } from "react";

interface SSEEvent {
  type: string;
  data: Record<string, unknown>;
}

export default function useSSE(
  storeId: number | null,
  onEvent: (event: SSEEvent) => void
) {
  const eventSourceRef = useRef<EventSource | null>(null);
  const onEventRef = useRef(onEvent);
  onEventRef.current = onEvent;

  useEffect(() => {
    if (!storeId) return;

    const url = `/api/stores/${storeId}/orders/stream`;
    const es = new EventSource(url);
    eventSourceRef.current = es;

    const handleEvent = (eventType: string) => (e: MessageEvent) => {
      try {
        const data = JSON.parse(e.data);
        onEventRef.current({ type: eventType, data });
      } catch {
        // ignore parse errors
      }
    };

    es.addEventListener("order_created", handleEvent("order_created"));
    es.addEventListener("order_updated", handleEvent("order_updated"));
    es.addEventListener("order_deleted", handleEvent("order_deleted"));
    es.addEventListener("session_completed", handleEvent("session_completed"));

    es.onerror = () => {
      // EventSource auto-reconnects
    };

    return () => {
      es.close();
      eventSourceRef.current = null;
    };
  }, [storeId]);

  const disconnect = useCallback(() => {
    eventSourceRef.current?.close();
    eventSourceRef.current = null;
  }, []);

  return { disconnect };
}
