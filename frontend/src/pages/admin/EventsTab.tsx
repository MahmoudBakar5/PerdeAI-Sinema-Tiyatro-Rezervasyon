import { Pencil, Plus, Trash2 } from "lucide-react";
import { useState } from "react";
import { EventFormModal } from "../../components/EventFormModal";
import { Modal } from "../../components/Modal";
import { ErrorBox, Loading } from "../../components/Status";
import { api, errorMessage } from "../../lib/api";
import { CATEGORY_LABELS, formatDateTime, formatPrice } from "../../lib/format";
import { useToast } from "../../lib/toast";
import type { EventItem } from "../../lib/types";
import { useAsync } from "../../lib/useAsync";

export function EventsTab() {
  const { data: events, error, reload } = useAsync(api.adminEvents, []);
  const [editing, setEditing] = useState<EventItem | "new" | null>(null);
  const [deleting, setDeleting] = useState<EventItem | null>(null);
  const toast = useToast();

  const remove = async () => {
    try {
      toast((await api.deleteEvent(deleting!.id)).message);
      await reload();
    } catch (caught) {
      toast(errorMessage(caught), "error");
    }
    setDeleting(null);
  };

  if (error) return <ErrorBox message={error} onRetry={reload} />;
  if (!events) return <Loading />;

  return (
    <section>
      <div className="mb-4 flex justify-end">
        <button type="button" className="btn-ana" onClick={() => setEditing("new")}>
          <Plus size={16} /> Yeni etkinlik
        </button>
      </div>

      <ul className="space-y-3">
        {events.map((event) => (
          <li key={event.id} className="panel flex flex-wrap items-center gap-4 p-4">
            <span aria-hidden className="h-12 w-2 rounded" style={{ background: event.poster_color }} />
            <div className="min-w-[14rem] flex-1">
              <p className="font-semibold">
                {event.title}
                {!event.is_active && <span className="ml-2 text-sm text-amber-300">Satışa kapalı</span>}
                {new Date(event.starts_at) <= new Date() && <span className="ml-2 text-sm text-duman">Geçmiş seans</span>}
              </p>
              <p className="text-sm text-duman">
                {CATEGORY_LABELS[event.category]}, {event.genre}, {formatDateTime(event.starts_at)}, {event.venue}
              </p>
            </div>
            <p className="text-sm">{formatPrice(event.base_price)} taban, {event.sold_seats}/60 satıldı</p>
            <div className="flex gap-2">
              <button type="button" className="btn-ikincil !p-2" aria-label={`${event.title} düzenle`}
                onClick={() => setEditing(event)}><Pencil size={16} /></button>
              <button type="button" className="btn-ikincil !p-2 hover:!border-rose-400" aria-label={`${event.title} sil`}
                onClick={() => setDeleting(event)}><Trash2 size={16} /></button>
            </div>
          </li>
        ))}
      </ul>

      {editing && (
        <EventFormModal event={editing === "new" ? null : editing} onClose={() => setEditing(null)}
          onSaved={(message) => {
            setEditing(null);
            toast(message);
            void reload();
          }} />
      )}
      {deleting && (
        <Modal title="Etkinliği sil" onClose={() => setDeleting(null)}>
          <p className="text-sm">
            “{deleting.title}” silinsin mi? Rezervasyon geçmişi varsa kayıt silinmez, yalnızca satışa kapatılır.
          </p>
          <div className="mt-4 flex justify-end gap-2">
            <button type="button" className="btn-ikincil" onClick={() => setDeleting(null)}>Vazgeç</button>
            <button type="button" className="btn bg-perde hover:bg-rose-700" onClick={remove}>Sil</button>
          </div>
        </Modal>
      )}
    </section>
  );
}
