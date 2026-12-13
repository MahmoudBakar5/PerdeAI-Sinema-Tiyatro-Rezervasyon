import { Loader2, Minus, Plus, Wand2 } from "lucide-react";
import { useState } from "react";
import { api, errorMessage } from "../lib/api";
import type { StrategyKey } from "../lib/types";

export const MAX_SEATS = 6;

const STRATEGIES: { key: StrategyKey; title: string; hint: string }[] = [
  { key: "optimal_center", title: "En iyi görüş", hint: "Salonun merkezine en yakın koltuklar" },
  { key: "economic", title: "En ekonomik", hint: "Toplam fiyatı en düşük koltuklar" },
];

interface Props {
  eventId: number;
  onPick: (seats: string[]) => void;
}

export function SmartSeatPicker({ eventId, onPick }: Props) {
  const [count, setCount] = useState(2);
  const [strategy, setStrategy] = useState<StrategyKey>("optimal_center");
  const [note, setNote] = useState<{ text: string; error: boolean } | null>(null);
  const [busy, setBusy] = useState(false);

  const suggest = async () => {
    setBusy(true);
    setNote(null);
    try {
      const result = await api.suggestSeats(eventId, count, strategy);
      onPick(result.seats);
      setNote({
        error: false,
        text: result.adjacent
          ? `${result.seats.join(", ")} seçildi.`
          : `Yan yana ${count} koltuk kalmadı; en uygun ayrı koltuklar seçildi.`,
      });
    } catch (caught) {
      setNote({ error: true, text: errorMessage(caught) });
    } finally {
      setBusy(false);
    }
  };

  return (
    <section aria-labelledby="akilli-baslik" className="panel p-4">
      <h3 id="akilli-baslik" className="text-xl">Akıllı koltuk seçici</h3>

      <div className="mt-3 flex items-center justify-between text-sm">
        <span>Kişi sayısı</span>
        <span className="flex items-center gap-3">
          <button type="button" className="btn-ikincil !p-1.5" aria-label="Kişi sayısını azalt"
            disabled={count === 1} onClick={() => setCount(count - 1)}><Minus size={14} /></button>
          <output className="w-4 text-center text-lg font-bold">{count}</output>
          <button type="button" className="btn-ikincil !p-1.5" aria-label="Kişi sayısını artır"
            disabled={count === MAX_SEATS} onClick={() => setCount(count + 1)}><Plus size={14} /></button>
        </span>
      </div>

      <fieldset className="mt-3 space-y-2">
        <legend className="sr-only">Seçim stratejisi</legend>
        {STRATEGIES.map((option) => (
          <label key={option.key}
            className={`flex cursor-pointer gap-3 rounded-xl border p-3 ${strategy === option.key ? "border-pirinc bg-pirinc/10" : "border-kenar"}`}>
            <input type="radio" name="strategy" className="mt-1 accent-[#e8b04b]" checked={strategy === option.key}
              onChange={() => setStrategy(option.key)} />
            <span>
              <span className="block text-sm font-semibold">{option.title}</span>
              <span className="block text-sm text-duman">{option.hint}</span>
            </span>
          </label>
        ))}
      </fieldset>

      <button type="button" className="btn-ikincil mt-3 w-full" onClick={suggest} disabled={busy}>
        {busy ? <Loader2 size={16} className="animate-spin" /> : <Wand2 size={16} />}
        Koltuk öner
      </button>
      {note && <p role="status" className={`mt-2 text-sm ${note.error ? "text-rose-300" : "text-duman"}`}>{note.text}</p>}
    </section>
  );
}
