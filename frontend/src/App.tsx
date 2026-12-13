import { lazy, Suspense, useState } from "react";
import { Header, type CustomerTab, type View } from "./components/Header";
import { Loading } from "./components/Status";
import { useAuth } from "./lib/auth";
import { BookingPage } from "./pages/BookingPage";
import { LoginPage } from "./pages/LoginPage";
import { MyTicketsPage } from "./pages/MyTicketsPage";
import { ProgramPage } from "./pages/ProgramPage";

// Grafik kütüphanesi yalnızca yönetici paneli açıldığında indirilir.
const AdminDashboard = lazy(() =>
  import("./pages/admin/AdminDashboard").then((module) => ({ default: module.AdminDashboard })),
);

export default function App() {
  const { user, loading } = useAuth();

  if (loading) return <Loading label="Oturum kontrol ediliyor" />;
  if (!user) return <LoginPage />;
  // key: farklı kullanıcı girdiğinde ekran durumu sıfırlanır.
  return <Workspace key={user.id} initialView={user.role === "admin" ? "admin" : "customer"} />;
}

function Workspace({ initialView }: { initialView: View }) {
  const [view, setView] = useState<View>(initialView);
  const [tab, setTab] = useState<CustomerTab>("program");
  const [eventId, setEventId] = useState<number | null>(null);

  const openTab = (next: CustomerTab) => {
    setTab(next);
    setEventId(null);
  };

  return (
    <>
      <Header view={view} onViewChange={setView} tab={tab} onTabChange={openTab} />
      <main className="mx-auto max-w-6xl px-4 py-6">
        {view === "admin" ? (
          <Suspense fallback={<Loading />}>
            <AdminDashboard />
          </Suspense>
        ) : eventId !== null ? (
          <BookingPage eventId={eventId} onBack={() => setEventId(null)} onShowTickets={() => openTab("tickets")} />
        ) : tab === "program" ? (
          <ProgramPage onSelect={setEventId} />
        ) : (
          <MyTicketsPage onBrowse={() => openTab("program")} />
        )}
      </main>
    </>
  );
}
