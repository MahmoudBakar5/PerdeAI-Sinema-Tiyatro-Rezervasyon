import { useEffect, useState } from "react";

type SeatMessage = { type: "snapshot" | "seats_sold" | "seats_released"; seats: string[] };

/**
 * Observer deseninin istemci ucu: sunucudaki koltuk değişikliklerini dinler.
 * Bağlantı koparsa artan aralıklarla yeniden bağlanır ve güncel görüntüyü alır.
 */
export function useSeatSocket(eventId: number, initial: string[]) {
  const [occupied, setOccupied] = useState<ReadonlySet<string>>(() => new Set(initial));
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    let socket: WebSocket | undefined;
    let retry: number | undefined;
    let heartbeat: number | undefined;
    let attempts = 0;
    let disposed = false;

    const connect = () => {
      const protocol = location.protocol === "https:" ? "wss" : "ws";
      const current = new WebSocket(`${protocol}://${location.host}/ws/events/${eventId}/seats`);
      socket = current;

      current.onopen = () => {
        attempts = 0;
        setConnected(true);
        heartbeat = window.setInterval(() => current.send("ping"), 25_000);
      };
      current.onmessage = (event) => {
        const message = JSON.parse(event.data) as SeatMessage;
        setOccupied((current) => {
          if (message.type === "snapshot") return new Set(message.seats);
          const next = new Set(current);
          for (const seat of message.seats) {
            if (message.type === "seats_sold") next.add(seat);
            else next.delete(seat);
          }
          return next;
        });
      };
      current.onclose = (event) => {
        window.clearInterval(heartbeat);
        setConnected(false);
        if (disposed || event.code === 4404) return;
        attempts += 1;
        retry = window.setTimeout(connect, Math.min(1000 * attempts, 5000));
      };
    };

    // Ertelenmiş ilk bağlantı: React StrictMode'un deneme amaçlı kurup söktüğü
    // etki gereksiz bir soket açmaz.
    retry = window.setTimeout(connect, 0);
    return () => {
      disposed = true;
      window.clearTimeout(retry);
      window.clearInterval(heartbeat);
      socket?.close();
    };
  }, [eventId]);

  return { occupied, connected };
}
