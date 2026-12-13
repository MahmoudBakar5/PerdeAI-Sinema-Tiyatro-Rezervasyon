import { LogOut } from "lucide-react";
import { useAuth } from "../lib/auth";

export type View = "admin" | "customer";
export type CustomerTab = "program" | "tickets";

interface Props {
  view: View;
  onViewChange: (view: View) => void;
  tab: CustomerTab;
  onTabChange: (tab: CustomerTab) => void;
}

export function Header({ view, onViewChange, tab, onTabChange }: Props) {
  const { user, signOut } = useAuth();

  return (
    <header className="sticky top-0 z-30 border-b border-kenar bg-salon/95">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
        <span className="font-afis text-2xl">PerdeAI</span>

        {view === "customer" && (
          <nav aria-label="Müşteri menüsü" className="flex gap-4">
            {([["program", "Program"], ["tickets", "Biletlerim"]] as const).map(([value, label]) => (
              <button key={value} type="button" onClick={() => onTabChange(value)}
                aria-current={tab === value ? "page" : undefined}
                className={`border-b-2 py-1 text-sm font-semibold ${tab === value ? "border-pirinc text-isik" : "border-transparent text-duman hover:text-isik"}`}>
                {label}
              </button>
            ))}
          </nav>
        )}

        <div className="ml-auto flex items-center gap-3">
          {user?.role === "admin" && (
            <div role="group" aria-label="Görünüm" className="flex rounded-lg border border-kenar p-0.5">
              {([["admin", "Yönetim"], ["customer", "Müşteri"]] as const).map(([value, label]) => (
                <button key={value} type="button" aria-pressed={view === value} onClick={() => onViewChange(value)}
                  className={`rounded-md px-3 py-1.5 text-sm font-semibold ${view === value ? "bg-pirinc text-salon" : "text-duman"}`}>
                  {label}
                </button>
              ))}
            </div>
          )}
          <span className="hidden text-sm text-duman sm:inline">{user?.full_name}</span>
          <button type="button" onClick={signOut} aria-label="Çıkış" className="btn-ikincil !px-3 !py-1.5">
            <LogOut size={15} /> <span className="hidden sm:inline">Çıkış</span>
          </button>
        </div>
      </div>
    </header>
  );
}
