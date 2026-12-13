import { Clock, MapPin, Star } from "lucide-react";
import { useState } from "react";
import { Poster } from "../components/Poster";
import { RecommenderBar } from "../components/RecommenderBar";
import { ErrorBox, Loading } from "../components/Status";
import { api } from "../lib/api";
import { CATEGORY_LABELS, formatDateTime, formatPrice } from "../lib/format";
import type { Category } from "../lib/types";
import { useAsync } from "../lib/useAsync";

const FILTERS: [Category | undefined, string][] = [
  [undefined, "Tümü"],
  ["cinema", CATEGORY_LABELS.cinema],
  ["theatre", CATEGORY_LABELS.theatre],
];

export function ProgramPage({ onSelect }: { onSelect: (eventId: number) => void }) {
  const [category, setCategory] = useState<Category | undefined>();
  const { data: events, error, reload } = useAsync(() => api.events(category), [category]);

  return (
    <div className="space-y-8">
      <RecommenderBar onSelect={onSelect} />

      <section aria-labelledby="program-baslik">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <h2 id="program-baslik" className="text-3xl">Program</h2>
          <div role="group" aria-label="Kategori" className="flex gap-2">
            {FILTERS.map(([value, label]) => (
              <button key={label} type="button" aria-pressed={category === value} onClick={() => setCategory(value)}
                className={`rounded-full px-4 py-1.5 text-sm font-semibold ${category === value ? "bg-isik text-salon" : "border border-kenar text-duman"}`}>
                {label}
              </button>
            ))}
          </div>
        </div>

        {error && <ErrorBox message={error} onRetry={reload} />}
        {!events && !error && <Loading />}
        {events?.length === 0 && <p className="py-10 text-center text-duman">Bu kategoride yaklaşan seans yok.</p>}

        <ul className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {events?.map((event) => (
            <li key={event.id} className="panel flex flex-col overflow-hidden">
              <Poster title={event.title} category={event.category} genre={`${CATEGORY_LABELS[event.category]}, ${event.genre}`}
                color={event.poster_color} className="h-44" />
              <div className="flex flex-1 flex-col gap-3 p-4">
                <p className="font-semibold">{formatDateTime(event.starts_at)}</p>
                <p className="text-sm text-duman">{event.description}</p>
                <ul className="flex flex-wrap gap-x-4 gap-y-1 text-sm text-duman">
                  <li className="flex items-center gap-1"><MapPin size={14} />{event.venue}</li>
                  <li className="flex items-center gap-1"><Clock size={14} />{event.duration_min} dk</li>
                  <li className="flex items-center gap-1"><Star size={14} className="text-pirinc" />{event.rating.toFixed(1)}</li>
                </ul>
                <div className="mt-auto flex items-end justify-between gap-3 pt-2">
                  <p className="text-sm text-duman">
                    <span className="block text-xl font-bold text-isik">{formatPrice(event.price_from)}</span>
                    {event.available_seats} boş koltuk
                  </p>
                  <button type="button" className="btn-ana" disabled={event.available_seats === 0}
                    onClick={() => onSelect(event.id)}>
                    {event.available_seats === 0 ? "Tükendi" : "Koltuk seç"}
                  </button>
                </div>
              </div>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
