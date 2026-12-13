import { QrCode } from "lucide-react";
import { useState } from "react";
import { ErrorBox, Loading } from "../components/Status";
import { Modal } from "../components/Modal";
import { TicketModal } from "../components/TicketModal";
import { api, errorMessage } from "../lib/api";
import { formatDateTime, formatPrice } from "../lib/format";
import { useToast } from "../lib/toast";
import type { Booking } from "../lib/types";
import { useAsync } from "../lib/useAsync";

export function MyTicketsPage({ onBrowse }: { onBrowse: () => void }) {
  const { data: bookings, error, reload } = useAsync(api.myBookings, []);
  const [open, setOpen] = useState<Booking | null>(null);
  const [cancelling, setCancelling] = useState<Booking | null>(null);
  const toast = useToast();

  const cancel = async () => {
    try {
      await api.cancelBooking(cancelling!.id);
      toast("Rezervasyon iptal edildi; koltuklar yeniden satışta.");
      await reload();
    } catch (caught) {
      toast(errorMessage(caught), "error");
    }
    setCancelling(null);
  };

  const canCancel = (booking: Booking) =>
    booking.status === "confirmed" &&
    new Date(booking.starts_at) > new Date() &&
    booking.tickets.every((ticket) => !ticket.checked_in_at);

  return (
    <section aria-labelledby="bilet-baslik">
      <h1 id="bilet-baslik" className="mb-5 text-4xl">Biletlerim</h1>
      {error && <ErrorBox message={error} onRetry={reload} />}
      {!bookings && !error && <Loading />}
      {bookings?.length === 0 && (
        <div className="panel p-10 text-center">
          <p className="text-duman">Henüz biletiniz yok.</p>
          <button type="button" className="btn-ana mt-4" onClick={onBrowse}>Programa göz at</button>
        </div>
      )}

      <ul className="grid gap-4 lg:grid-cols-2">
        {bookings?.map((booking) => {
          const cancelled = booking.status === "cancelled";
          return (
            <li key={booking.id} className={`panel flex overflow-hidden ${cancelled ? "opacity-60" : ""}`}>
              <div className="flex-1 p-4">
                <h2 className="text-xl">{booking.event_title}</h2>
                <p className="mt-1 text-sm text-duman">{formatDateTime(booking.starts_at)}</p>
                <p className="text-sm text-duman">{booking.venue}</p>
                <p className="mt-3 text-sm">
                  Koltuk <strong>{booking.seats.join(", ")}</strong>, {formatPrice(booking.total_price)}
                </p>
                <p className="text-sm text-duman">{booking.code}, kart sonu {booking.card_last4}</p>
              </div>
              <div className="delikli flex w-32 flex-col items-center justify-center gap-2 p-3">
                {cancelled ? (
                  <span className="text-sm font-semibold text-rose-300">İptal edildi</span>
                ) : (
                  <button type="button" className="btn-ana !px-3" onClick={() => setOpen(booking)}>
                    <QrCode size={16} /> Bileti aç
                  </button>
                )}
                {canCancel(booking) && (
                  <button type="button" className="text-sm text-duman underline hover:text-rose-300"
                    onClick={() => setCancelling(booking)}>
                    İptal et
                  </button>
                )}
              </div>
            </li>
          );
        })}
      </ul>

      {open && <TicketModal booking={open} onClose={() => setOpen(null)} />}
      {cancelling && (
        <Modal title="Rezervasyonu iptal et" onClose={() => setCancelling(null)}>
          <p className="text-sm">
            {cancelling.event_title} için {cancelling.seats.join(", ")} koltukları yeniden satışa açılacak.
          </p>
          <div className="mt-4 flex justify-end gap-2">
            <button type="button" className="btn-ikincil" onClick={() => setCancelling(null)}>Vazgeç</button>
            <button type="button" className="btn bg-perde hover:bg-rose-700" onClick={cancel}>İptal et</button>
          </div>
        </Modal>
      )}
    </section>
  );
}
