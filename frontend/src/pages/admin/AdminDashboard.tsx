import { useState } from "react";
import { BookingsTab } from "./BookingsTab";
import { CheckInTab } from "./CheckInTab";
import { EventsTab } from "./EventsTab";
import { Overview } from "./Overview";

const TABS = [
  ["overview", "Genel bakış"],
  ["events", "Etkinlikler"],
  ["bookings", "Rezervasyonlar"],
  ["checkin", "Bilet kontrol"],
] as const;

export function AdminDashboard() {
  const [tab, setTab] = useState<(typeof TABS)[number][0]>("overview");
  const [code, setCode] = useState("");

  const sendToCheckIn = (ticketCode: string) => {
    setCode(ticketCode);
    setTab("checkin");
  };

  return (
    <div>
      <h1 className="mb-4 text-4xl">Yönetim paneli</h1>
      <div role="tablist" className="mb-6 flex gap-1 overflow-x-auto border-b border-kenar">
        {TABS.map(([value, label]) => (
          <button key={value} type="button" role="tab" aria-selected={tab === value} onClick={() => setTab(value)}
            className={`whitespace-nowrap border-b-2 px-3 py-2 text-sm font-semibold ${tab === value ? "border-pirinc text-isik" : "border-transparent text-duman"}`}>
            {label}
          </button>
        ))}
      </div>
      {tab === "overview" && <Overview />}
      {tab === "events" && <EventsTab />}
      {tab === "bookings" && <BookingsTab onCheckIn={sendToCheckIn} />}
      {tab === "checkin" && <CheckInTab initialCode={code} />}
    </div>
  );
}
