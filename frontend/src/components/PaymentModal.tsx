import { Loader2, Lock } from "lucide-react";
import { useState, type FormEvent } from "react";
import { errorMessage } from "../lib/api";
import { formatPrice } from "../lib/format";
import type { PaymentInfo, Quote } from "../lib/types";
import { Modal } from "./Modal";

interface Props {
  quote: Quote;
  onPay: (payment: PaymentInfo) => Promise<void>;
  onClose: () => void;
}

const TEST_CARD: PaymentInfo = {
  card_holder: "Demo Kullanıcı", card_number: "4242 4242 4242 4242", expiry: "12/30", cvv: "123",
};

const groupDigits = (value: string) =>
  value.replace(/\D/g, "").slice(0, 16).replace(/(\d{4})(?=\d)/g, "$1 ");
const formatExpiry = (value: string) => {
  const digits = value.replace(/\D/g, "").slice(0, 4);
  return digits.length > 2 ? `${digits.slice(0, 2)}/${digits.slice(2)}` : digits;
};

export function PaymentModal({ quote, onPay, onClose }: Props) {
  const [form, setForm] = useState<PaymentInfo>({ card_holder: "", card_number: "", expiry: "", cvv: "" });
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const update = (patch: Partial<PaymentInfo>) => setForm((current) => ({ ...current, ...patch }));

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await new Promise((resolve) => setTimeout(resolve, 900)); // banka onayı benzetimi
      await onPay(form);
    } catch (caught) {
      setError(errorMessage(caught));
      setBusy(false);
    }
  };

  return (
    <Modal title="Ödeme" onClose={busy ? () => {} : onClose}>
      <p className="mb-4 rounded-lg bg-salon p-3 text-sm text-duman">
        Bu bir ödeme benzetimidir; gerçek para çekilmez.{" "}
        <button type="button" className="font-semibold text-pirinc underline" onClick={() => setForm(TEST_CARD)}>
          Test kartını doldur
        </button>
      </p>

      <ul className="mb-4 space-y-1 text-sm">
        {Object.entries(quote.prices).map(([seat, price]) => (
          <li key={seat} className="flex justify-between"><span>Koltuk {seat}</span><span>{formatPrice(price)}</span></li>
        ))}
        <li className="flex justify-between border-t border-kenar pt-2 text-base font-bold">
          <span>Toplam ({quote.pricing_name})</span><span>{formatPrice(quote.total_price)}</span>
        </li>
      </ul>

      <form onSubmit={submit} className="space-y-3">
        <label className="block text-sm">
          Kart üzerindeki ad
          <input className="girdi mt-1" value={form.card_holder} required minLength={3} maxLength={80}
            autoComplete="cc-name" onChange={(e) => update({ card_holder: e.target.value })} />
        </label>
        <label className="block text-sm">
          Kart numarası
          <input className="girdi mt-1" value={form.card_number} required minLength={19} inputMode="numeric"
            autoComplete="cc-number" placeholder="0000 0000 0000 0000"
            onChange={(e) => update({ card_number: groupDigits(e.target.value) })} />
        </label>
        <div className="grid grid-cols-2 gap-3">
          <label className="block text-sm">
            Son kullanma (AA/YY)
            <input className="girdi mt-1" value={form.expiry} required pattern="(0[1-9]|1[0-2])/[0-9]{2}"
              inputMode="numeric" autoComplete="cc-exp" placeholder="AA/YY"
              onChange={(e) => update({ expiry: formatExpiry(e.target.value) })} />
          </label>
          <label className="block text-sm">
            CVV
            <input className="girdi mt-1" value={form.cvv} required pattern="[0-9]{3}" inputMode="numeric"
              autoComplete="cc-csc" type="password"
              onChange={(e) => update({ cvv: e.target.value.replace(/\D/g, "").slice(0, 3) })} />
          </label>
        </div>

        {error && <p role="alert" className="text-sm text-rose-300">{error}</p>}

        <button type="submit" className="btn-ana w-full" disabled={busy}>
          {busy ? <Loader2 size={16} className="animate-spin" /> : <Lock size={16} />}
          {busy ? "Ödeme onaylanıyor" : `${formatPrice(quote.total_price)} öde`}
        </button>
      </form>
    </Modal>
  );
}
