import { ErrorBox, Loading } from "../../components/Status";
import { api, errorMessage } from "../../lib/api";
import { formatDateTime, formatPrice } from "../../lib/format";
import { useToast } from "../../lib/toast";
import type { Booking } from "../../lib/types";
import { useAsync } from "../../lib/useAsync";

export function BookingsTab({ onCheckIn }: { onCheckIn: (ticketCode: string) => void }) {
  const { data: bookings, error, reload } = useAsync(api.adminBookings, []);
  const toast = useToast();

  const cancel = async (booking: Booking) => {
    if (!window.confirm(`${booking.code} numaralı rezervasyon iptal edilsin mi?`)) return;
    try {
      await api.cancelBooking(booking.id);
      toast("Rezervasyon iptal edildi.");
      await reload();
    } catch (caught) {
      toast(errorMessage(caught), "error");
    }
  };

  if (error) return <ErrorBox message={error} onRetry={reload} />;
  if (!bookings) return <Loading />;
  if (bookings.length === 0) return <p className="py-10 text-center text-duman">Henüz rezervasyon yok.</p>;

  return (
    <div className="panel overflow-x-auto p-4">
      <table className="w-full min-w-[48rem] text-sm">
        <thead className="text-left text-duman">
          <tr>
            {["Kod", "Müşteri", "Etkinlik", "Biletler (kontrol için tıklayın)", "Tutar", "Durum"].map((head) => (
              <th key={head} className="pb-2 pr-3 font-medium">{head}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {bookings.map((booking) => (
            <tr key={booking.id} className="border-t border-kenar align-top">
              <td className="py-3 pr-3 font-mono">{booking.code}</td>
              <td className="py-3 pr-3">{booking.customer_name}</td>
              <td className="py-3 pr-3">
                {booking.event_title}
                <span className="block text-duman">{formatDateTime(booking.starts_at)}</span>
              </td>
              <td className="py-3 pr-3">
                {booking.status === "cancelled" ? booking.seats.join(", ") : (
                  <span className="flex flex-wrap gap-1.5">
                    {booking.tickets.map((ticket) => (
                      <button key={ticket.ticket_code} type="button" title={ticket.ticket_code}
                        onClick={() => onCheckIn(ticket.ticket_code)}
                        className={`rounded-md border px-2 py-0.5 ${ticket.checked_in_at ? "border-emerald-500 text-emerald-300" : "border-kenar hover:border-pirinc"}`}>
                        {ticket.seat_code}{ticket.checked_in_at && " ✓"}
                      </button>
                    ))}
                  </span>
                )}
              </td>
              <td className="py-3 pr-3 tabular-nums">{formatPrice(booking.total_price)}</td>
              <td className="py-3">
                {booking.status === "cancelled" ? (
                  <span className="text-rose-300">İptal</span>
                ) : (
                  <span className="flex flex-col items-start">
                    Onaylı
                    <button type="button" className="text-duman underline hover:text-rose-300"
                      onClick={() => void cancel(booking)}>İptal et</button>
                  </span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
