import { motion } from "framer-motion";
import { CircleCheck, CircleX, Loader2, ScanLine } from "lucide-react";
import { useState, type FormEvent } from "react";
import { api, errorMessage } from "../../lib/api";
import type { CheckInResult } from "../../lib/types";

type Outcome = { ok: true; data: CheckInResult } | { ok: false; message: string };

export function CheckInTab({ initialCode }: { initialCode: string }) {
  const [code, setCode] = useState(initialCode);
  const [outcome, setOutcome] = useState<Outcome | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setBusy(true);
    try {
      setOutcome({ ok: true, data: await api.checkIn(code.trim()) });
      setCode("");
    } catch (caught) {
      setOutcome({ ok: false, message: errorMessage(caught) });
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="mx-auto max-w-md">
      <form onSubmit={submit} className="panel p-5">
        <label className="block text-sm">
          Bilet kodu veya QR içeriği
          <input className="girdi mt-2 font-mono" value={code} autoFocus required minLength={4} maxLength={60}
            placeholder="SNM-XXXXXXXXXX" onChange={(e) => setCode(e.target.value)} />
        </label>
        <p className="mt-2 text-sm text-duman">USB karekod okuyucu kullanıyorsanız imleç bu alandayken okutun.</p>
        <button type="submit" className="btn-ana mt-4 w-full" disabled={busy}>
          {busy ? <Loader2 size={16} className="animate-spin" /> : <ScanLine size={16} />}
          Girişi onayla
        </button>
      </form>

      {outcome && (
        <motion.div key={outcome.ok ? outcome.data.ticket_code : outcome.message} role="status"
          initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }}
          className={`mt-4 rounded-2xl border-2 p-5 text-center ${outcome.ok ? "border-emerald-400" : "border-rose-400"}`}>
          {outcome.ok ? (
            <>
              <CircleCheck size={44} className="mx-auto text-emerald-400" />
              <p className="mt-2 font-semibold">{outcome.data.message}</p>
              <p className="mt-2 font-afis text-2xl">Koltuk {outcome.data.seat_code}</p>
              <p className="text-sm text-duman">{outcome.data.customer_name}, {outcome.data.event_title}</p>
            </>
          ) : (
            <>
              <CircleX size={44} className="mx-auto text-rose-400" />
              <p className="mt-2 font-semibold">{outcome.message}</p>
            </>
          )}
        </motion.div>
      )}
    </section>
  );
}
