import { Loader2 } from "lucide-react";
import { useState, type FormEvent, type ReactNode } from "react";
import { api, errorMessage } from "../lib/api";
import { CATEGORY_LABELS } from "../lib/format";
import type { Category, EventInput, EventItem } from "../lib/types";
import { Modal } from "./Modal";

interface Props {
  event: EventItem | null; // null ise yeni kayıt
  onSaved: (message: string) => void;
  onClose: () => void;
}

function initialValues(event: EventItem | null) {
  return {
    title: event?.title ?? "",
    category: event?.category ?? ("cinema" as Category),
    genre: event?.genre ?? "",
    description: event?.description ?? "",
    venue: event?.venue ?? "",
    starts_at: event?.starts_at.slice(0, 16) ?? "",
    duration_min: event?.duration_min ?? 120,
    base_price: event?.base_price ?? 200,
    rating: event?.rating ?? 8,
    tags: event?.tags.join(", ") ?? "",
    poster_color: event?.poster_color ?? "#7c3aed",
    is_active: event?.is_active ?? true,
  };
}

export function EventFormModal({ event, onSaved, onClose }: Props) {
  const [form, setForm] = useState(() => initialValues(event));
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const set = <K extends keyof typeof form>(key: K, value: (typeof form)[K]) =>
    setForm((current) => ({ ...current, [key]: value }));

  const submit = async (submitEvent: FormEvent) => {
    submitEvent.preventDefault();
    setBusy(true);
    setError(null);
    const payload: EventInput = {
      ...form,
      tags: form.tags.split(",").map((tag) => tag.trim()).filter(Boolean),
    };
    try {
      if (event) await api.updateEvent(event.id, payload);
      else await api.createEvent(payload);
      onSaved(event ? "Etkinlik güncellendi." : "Etkinlik eklendi.");
    } catch (caught) {
      setError(errorMessage(caught));
      setBusy(false);
    }
  };

  return (
    <Modal title={event ? "Etkinliği düzenle" : "Yeni etkinlik"} onClose={onClose} wide>
      <form onSubmit={submit} className="grid gap-3 sm:grid-cols-2">
        <Field label="Başlık" full>
          <input className="girdi" value={form.title} required minLength={2} maxLength={120}
            onChange={(e) => set("title", e.target.value)} />
        </Field>
        <Field label="Kategori">
          <select className="girdi" value={form.category} onChange={(e) => set("category", e.target.value as Category)}>
            {Object.entries(CATEGORY_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </select>
        </Field>
        <Field label="Tür">
          <input className="girdi" value={form.genre} required minLength={2} maxLength={40}
            onChange={(e) => set("genre", e.target.value)} />
        </Field>
        <Field label="Açıklama (en az 10 karakter)" full>
          <textarea className="girdi" rows={3} value={form.description} required minLength={10} maxLength={600}
            onChange={(e) => set("description", e.target.value)} />
        </Field>
        <Field label="Salon">
          <input className="girdi" value={form.venue} required minLength={2} maxLength={80}
            onChange={(e) => set("venue", e.target.value)} />
        </Field>
        <Field label="Tarih ve saat">
          <input className="girdi" type="datetime-local" value={form.starts_at} required
            onChange={(e) => set("starts_at", e.target.value)} />
        </Field>
        <Field label="Süre (dakika)">
          <input className="girdi" type="number" min={30} max={360} value={form.duration_min} required
            onChange={(e) => set("duration_min", Number(e.target.value))} />
        </Field>
        <Field label="Taban fiyat (TL)">
          <input className="girdi" type="number" min={1} max={10000} value={form.base_price} required
            onChange={(e) => set("base_price", Number(e.target.value))} />
        </Field>
        <Field label="Puan (0-10)">
          <input className="girdi" type="number" min={0} max={10} step={0.1} value={form.rating} required
            onChange={(e) => set("rating", Number(e.target.value))} />
        </Field>
        <Field label="Afiş rengi">
          <input className="girdi h-11" type="color" value={form.poster_color}
            onChange={(e) => set("poster_color", e.target.value)} />
        </Field>
        <Field label="Etiketler (virgülle ayırın)" full>
          <input className="girdi" value={form.tags} placeholder="komedi, aile"
            onChange={(e) => set("tags", e.target.value)} />
        </Field>
        <label className="flex items-center gap-2 text-sm sm:col-span-2">
          <input type="checkbox" className="accent-[#e8b04b]" checked={form.is_active}
            onChange={(e) => set("is_active", e.target.checked)} />
          Satışa açık
        </label>
        {error && <p role="alert" className="text-sm text-rose-300 sm:col-span-2">{error}</p>}
        <div className="flex justify-end gap-2 sm:col-span-2">
          <button type="button" className="btn-ikincil" onClick={onClose}>Vazgeç</button>
          <button type="submit" className="btn-ana" disabled={busy}>
            {busy && <Loader2 size={16} className="animate-spin" />}
            {event ? "Değişiklikleri kaydet" : "Etkinliği ekle"}
          </button>
        </div>
      </form>
    </Modal>
  );
}

function Field({ label, full, children }: { label: string; full?: boolean; children: ReactNode }) {
  return (
    <label className={`block text-sm ${full ? "sm:col-span-2" : ""}`}>
      <span className="mb-1 block">{label}</span>
      {children}
    </label>
  );
}
