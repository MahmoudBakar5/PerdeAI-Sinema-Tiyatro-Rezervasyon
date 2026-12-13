import { ChevronLeft, ChevronRight, Download } from "lucide-react";
import { useState } from "react";
import { formatDateTime, formatPrice } from "../lib/format";
import type { Booking } from "../lib/types";
import { Modal } from "./Modal";

export function TicketModal({ booking, onClose }: { booking: Booking; onClose: () => void }) {
  const [index, setIndex] = useState(0);
  const ticket = booking.tickets[index];
  const many = booking.tickets.length > 1;

  return (
    <Modal title={booking.event_title} onClose={onClose}>
      <p className="text-sm text-duman">{formatDateTime(booking.starts_at)}, {booking.venue}</p>

      <div className="mt-4 rounded-2xl bg-isik p-4 text-center text-salon">
        <p className="text-sm font-semibold">{ticket.type_label}</p>
        {ticket.qr_code && (
          <img src={ticket.qr_code} alt={`${ticket.seat_code} koltuğu için QR kod`} className="mx-auto my-2 w-48" />
        )}
        <p className="font-afis text-3xl">Koltuk {ticket.seat_code}</p>
        <p className="select-all font-mono text-sm">{ticket.ticket_code}</p>
        <p className="mt-1 text-sm">{formatPrice(ticket.price)}{ticket.checked_in_at && ", giriş yapıldı"}</p>
      </div>

      {many && (
        <div className="mt-3 flex items-center justify-center gap-4 text-sm">
          <button type="button" className="btn-ikincil !p-2" aria-label="Önceki bilet" disabled={index === 0}
            onClick={() => setIndex(index - 1)}><ChevronLeft size={16} /></button>
          <span>{index + 1} / {booking.tickets.length}</span>
          <button type="button" className="btn-ikincil !p-2" aria-label="Sonraki bilet"
            disabled={index === booking.tickets.length - 1}
            onClick={() => setIndex(index + 1)}><ChevronRight size={16} /></button>
        </div>
      )}

      <p className="mt-3 text-sm text-duman">{ticket.entry_note}</p>
      {ticket.qr_code && (
        <a className="btn-ikincil mt-3 w-full" href={ticket.qr_code} download={`${ticket.ticket_code}.png`}>
          <Download size={16} /> QR kodu indir
        </a>
      )}
    </Modal>
  );
}
