import { motion } from "framer-motion";
import { Loader2, Sparkles } from "lucide-react";
import { useState, type FormEvent } from "react";
import { api, errorMessage } from "../lib/api";
import { formatDateTime, formatPrice } from "../lib/format";
import type { Recommendation } from "../lib/types";

const EXAMPLES = [
  "Hafta sonu gülmek istiyorum",
  "Çocuklarla izlenecek bir film",
  "Akşam romantik bir oyun",
  "Ucuz bir gerilim",
];

export function RecommenderBar({ onSelect }: { onSelect: (eventId: number) => void }) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<Recommendation[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const search = async (text: string) => {
    setQuery(text);
    setBusy(true);
    setError(null);
    try {
      setResults(await api.recommend(text));
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setBusy(false);
    }
  };

  const submit = (event: FormEvent) => {
    event.preventDefault();
    void search(query);
  };

  return (
    <section aria-labelledby="oneri-baslik" className="panel sahne-isigi p-5 sm:p-6">
      <h2 id="oneri-baslik" className="text-3xl">Bu akşam ne izlesek?</h2>
      <p className="mt-1 text-sm text-duman">
        Canınızın ne istediğini yazın; öneri motoru bilet geçmişinizi de hesaba katar.
      </p>

      <form onSubmit={submit} className="mt-4 flex flex-col gap-2 sm:flex-row">
        <input className="girdi" value={query} onChange={(e) => setQuery(e.target.value)} maxLength={200}
          aria-label="Ne izlemek istersiniz?" placeholder="Örneğin: hafta sonu komik bir tiyatro oyunu" />
        <button type="submit" className="btn-ana shrink-0" disabled={busy}>
          {busy ? <Loader2 size={16} className="animate-spin" /> : <Sparkles size={16} />}
          Öneri al
        </button>
      </form>

      <div className="mt-3 flex flex-wrap gap-2">
        {EXAMPLES.map((example) => (
          <button key={example} type="button" disabled={busy} onClick={() => void search(example)}
            className="rounded-full border border-kenar px-3 py-1 text-sm text-duman hover:border-pirinc hover:text-isik">
            {example}
          </button>
        ))}
      </div>

      {error && <p role="alert" className="mt-4 text-sm text-rose-300">{error}</p>}
      {results?.length === 0 && <p className="mt-4 text-sm text-duman">Şu an satışta olan bir etkinlik yok.</p>}

      {results && results.length > 0 && (
        <motion.ol initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }}
          className="mt-5 grid gap-3 overflow-hidden md:grid-cols-3">
          {results.map(({ event, reasons }, index) => (
            <li key={event.id}>
              <button type="button" onClick={() => onSelect(event.id)}
                className="h-full w-full rounded-xl border border-kenar bg-salon p-4 text-left hover:border-pirinc">
                <span className="flex items-baseline gap-2">
                  <span className="font-afis text-2xl text-pirinc">{index + 1}.</span>
                  <span className="font-afis text-lg leading-tight">{event.title}</span>
                </span>
                <span className="mt-1 block text-sm text-duman">
                  {formatDateTime(event.starts_at)}, {formatPrice(event.price_from)}’den
                </span>
                <span className="mt-3 block space-y-1 text-sm">
                  {reasons.slice(0, 3).map((reason) => (
                    <span key={reason} className="block">{reason}</span>
                  ))}
                </span>
              </button>
            </li>
          ))}
        </motion.ol>
      )}
    </section>
  );
}
