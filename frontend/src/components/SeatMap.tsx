import { motion } from "framer-motion";
import { Fragment } from "react";
import { formatPrice } from "../lib/format";
import type { Category, Seat, Zone } from "../lib/types";

const ZONE_STYLES: Record<Zone, string> = {
  economy: "border-teal-400/70 text-teal-200 hover:bg-teal-400/25",
  vip: "border-pirinc text-pirinc hover:bg-pirinc/25",
  standard: "border-violet-400/70 text-violet-200 hover:bg-violet-400/25",
};
const ZONE_NAMES: [Zone, string][] = [["economy", "Ekonomik"], ["vip", "VIP"], ["standard", "Standart"]];
const COLUMNS = "1rem repeat(5, minmax(0, 1fr)) 0.75rem repeat(5, minmax(0, 1fr)) 1rem";

interface Props {
  seats: Seat[];
  seatsPerRow: number;
  occupied: ReadonlySet<string>;
  selected: string[];
  category: Category;
  onToggle: (code: string) => void;
}

export function SeatMap({ seats, seatsPerRow, occupied, selected, category, onToggle }: Props) {
  const rows = [...new Set(seats.map((seat) => seat.row))];

  return (
    <div className="mx-auto w-full max-w-xl">
      <div aria-hidden className="mx-6 mb-8 text-center">
        <div className="h-6 rounded-[50%_50%_0_0/100%_100%_0_0] border-t-4 border-isik/80 shadow-[0_-14px_30px_-6px_rgba(244,237,228,.45)]" />
        <span className="text-sm text-duman">{category === "cinema" ? "Beyaz perde" : "Sahne"}</span>
      </div>

      <div role="group" aria-label="Koltuk planı" className="space-y-1.5 sm:space-y-2">
        {rows.map((row) => (
          <div key={row} className="grid items-center gap-1 sm:gap-1.5" style={{ gridTemplateColumns: COLUMNS }}>
            <span aria-hidden className="text-xs font-bold text-duman">{row}</span>
            {seats.filter((seat) => seat.row === row).map((seat) => {
              const taken = occupied.has(seat.code);
              const picked = selected.includes(seat.code);
              const state = taken ? "dolu" : picked ? "seçili" : "boş";
              return (
                <Fragment key={seat.code}>
                  {seat.number === seatsPerRow / 2 + 1 && <span aria-hidden />}
                  <motion.button
                    type="button"
                    data-seat={seat.code}
                    disabled={taken}
                    aria-pressed={picked}
                    aria-label={`${seat.code}, ${seat.zone_label}, ${formatPrice(seat.price)}, ${state}`}
                    title={`${seat.code}: ${seat.zone_label}, ${formatPrice(seat.price)}`}
                    onClick={() => onToggle(seat.code)}
                    whileTap={{ scale: 0.85 }}
                    animate={{ scale: picked ? 1.08 : 1 }}
                    className={`aspect-square rounded-t-lg rounded-b-sm border-2 text-[0.65rem] font-bold transition-colors sm:text-xs ${
                      taken
                        ? "cursor-not-allowed border-transparent bg-kenar text-duman/50"
                        : picked
                          ? "border-isik bg-isik text-salon"
                          : ZONE_STYLES[seat.zone]
                    }`}
                  >
                    {taken ? "✕" : seat.number}
                  </motion.button>
                </Fragment>
              );
            })}
            <span aria-hidden className="text-right text-xs font-bold text-duman">{row}</span>
          </div>
        ))}
      </div>

      <ul className="mt-6 flex flex-wrap justify-center gap-x-5 gap-y-2 text-sm text-duman">
        {ZONE_NAMES.map(([zone, label]) => (
          <li key={zone} className="flex items-center gap-2">
            <span className={`h-4 w-4 rounded border-2 ${ZONE_STYLES[zone]}`} />
            {label} {formatPrice(seats.find((seat) => seat.zone === zone)?.price ?? 0)}
          </li>
        ))}
        <li className="flex items-center gap-2"><span className="h-4 w-4 rounded bg-isik" />Seçili</li>
        <li className="flex items-center gap-2"><span className="h-4 w-4 rounded bg-kenar" />Dolu</li>
      </ul>
    </div>
  );
}
