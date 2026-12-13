import { AnimatePresence, motion } from "framer-motion";
import { ArrowLeft, Wifi, WifiOff } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { PaymentModal } from "../components/PaymentModal";
import { SeatMap } from "../components/SeatMap";
import { MAX_SEATS, SmartSeatPicker } from "../components/SmartSeatPicker";
import { ErrorBox, Loading } from "../components/Status";
import { TicketModal } from "../components/TicketModal";
import { useSeatSocket } from "../hooks/useSeatSocket";
import { api, errorMessage } from "../lib/api";
import { formatDateTime, formatPrice } from "../lib/format";
import { useToast } from "../lib/toast";
import type { Booking, EventItem, PaymentInfo, Quote, SeatMapData } from "../lib/types";
import { useAsync } from "../lib/useAsync";

interface Props {
  eventId: number;
  onBack: () => void;
  onShowTickets: () => void;
}

export function BookingPage({ eventId, onBack, onShowTickets }: Props) {
  const { data, error, reload } = useAsync(
    () => Promise.all([api.event(eventId), api.seats(eventId)]),
    [eventId],
  );

  return (
    <div>
      <button type="button" onClick={onBack} className="mb-4 flex items-center gap-2 text-sm text-duman hover:text-isik">
        <ArrowLeft size={16} /> Programa dön
      </button>
      {error && <ErrorBox message={error} onRetry={reload} />}
      {!data && !error && <Loading label="Salon hazırlanıyor" />}
      {data && <Hall event={data[0]} map={data[1]} onShowTickets={onShowTickets} />}
    </div>
  );
}

function Hall({ event, map, onShowTickets }: { event: EventItem; map: SeatMapData; onShowTickets: () => void }) {
  const toast = useToast();
  const { occupied, connected } = useSeatSocket(
    event.id,
    map.seats.filter((seat) => seat.occupied).map((seat) => seat.code),
  );
  const [selected, setSelected] = useState<string[]>([]);
  const [quote, setQuote] = useState<Quote | null>(null);
  const [booking, setBooking] = useState<Booking | null>(null);
  // Kendi satın alımımızın canlı bildirimi "başkası aldı" uyarısı üretmesin.
  const paying = useRef(false);

  useEffect(() => {
    if (paying.current) return;
    const lost = selected.filter((code) => occupied.has(code));
    if (lost.length === 0) return;
    setSelected(selected.filter((code) => !occupied.has(code)));
    setQuote(null);
    toast(`${lost.join(", ")} az önce satıldı, seçiminizden çıkarıldı.`, "error");
  }, [occupied, selected, toast]);

  const toggle = (code: string) => {
    if (selected.includes(code)) setSelected(selected.filter((item) => item !== code));
    else if (selected.length >= MAX_SEATS) toast(`En fazla ${MAX_SEATS} koltuk seçebilirsiniz.`, "error");
    else setSelected([...selected, code]);
  };

  const openPayment = async () => {
    try {
      setQuote(await api.quote(event.id, selected));
    } catch (caught) {
      toast(errorMessage(caught), "error");
    }
  };

  const pay = async (payment: PaymentInfo) => {
    paying.current = true;
    try {
      const result = await api.book(event.id, selected, payment);
      setSelected([]);
      setQuote(null);
      setBooking(result);
      toast("Ödeme onaylandı. Biletleriniz hazır.");
    } catch (caught) {
      // Koltuk kapıldıysa listeyi yenile ki yukarıdaki etki seçimi temizlesin.
      setSelected((current) => [...current]);
      throw caught;
    } finally {
      paying.current = false;
    }
  };

  const chosen = map.seats.filter((seat) => selected.includes(seat.code));
  const total = chosen.reduce((sum, seat) => sum + seat.price, 0);

  return (
    <>
      <header className="mb-5">
        <h1 className="text-4xl">{event.title}</h1>
        <p className="mt-1 text-duman">{formatDateTime(event.starts_at)}, {event.venue}</p>
        <p className="mt-1 text-sm text-duman">{map.pricing_name}</p>
      </header>

      <div className="grid items-start gap-5 lg:grid-cols-[1fr_20rem]">
        <section className="panel p-3 sm:p-6">
          <p role="status" className={`mb-3 flex items-center justify-end gap-2 text-sm ${connected ? "text-emerald-300" : "text-amber-300"}`}>
            {connected ? <Wifi size={15} /> : <WifiOff size={15} />}
            {connected ? "Koltuklar canlı güncelleniyor" : "Canlı bağlantı kuruluyor"}
          </p>
          <SeatMap seats={map.seats} seatsPerRow={map.seats_per_row} occupied={occupied} selected={selected}
            category={event.category} onToggle={toggle} />
        </section>

        <aside className="space-y-4">
          <SmartSeatPicker eventId={event.id} onPick={setSelected} />

          <section aria-labelledby="secim-baslik" className="panel p-4">
            <h3 id="secim-baslik" className="text-xl">Seçiminiz</h3>
            {chosen.length === 0 && (
              <p className="mt-2 text-sm text-duman">Plandan koltuk seçin ya da akıllı seçiciyi kullanın.</p>
            )}
            <ul className="mt-2 space-y-1 text-sm">
              <AnimatePresence initial={false}>
                {chosen.map((seat) => (
                  <motion.li key={seat.code} initial={{ opacity: 0, x: -8 }} animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0 }} className="flex justify-between">
                    <span>{seat.code}, {seat.zone_label}</span><span>{formatPrice(seat.price)}</span>
                  </motion.li>
                ))}
              </AnimatePresence>
            </ul>
            <p className="mt-3 flex justify-between border-t border-kenar pt-3 text-lg font-bold">
              <span>Toplam</span><span>{formatPrice(total)}</span>
            </p>
            <button type="button" className="btn-ana mt-3 w-full" disabled={chosen.length === 0} onClick={openPayment}>
              Ödemeye geç
            </button>
          </section>
        </aside>
      </div>

      {quote && <PaymentModal quote={quote} onPay={pay} onClose={() => setQuote(null)} />}
      {booking && (
        <TicketModal booking={booking} onClose={() => {
          setBooking(null);
          onShowTickets();
        }} />
      )}
    </>
  );
}
