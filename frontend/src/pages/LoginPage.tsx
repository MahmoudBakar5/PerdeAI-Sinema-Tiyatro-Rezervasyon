import { motion } from "framer-motion";
import { Eye, EyeOff, Loader2 } from "lucide-react";
import { useState, type FormEvent } from "react";
import { api, errorMessage } from "../lib/api";
import { useAuth } from "../lib/auth";

const DEMO_ACCOUNTS = [
  { label: "Demo müşteri", username: "demo", password: "123456" },
  { label: "Yönetici", username: "admin", password: "a12345" },
];

export function LoginPage() {
  const { signIn } = useAuth();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [username, setUsername] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [visible, setVisible] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const authenticate = async (name: string, secret: string) => {
    setBusy(true);
    setError(null);
    try {
      signIn(
        mode === "register"
          ? await api.register(name, fullName, secret)
          : await api.login(name, secret),
      );
    } catch (caught) {
      setError(errorMessage(caught));
      setBusy(false);
    }
  };

  const submit = (event: FormEvent) => {
    event.preventDefault();
    void authenticate(username.trim(), password);
  };

  return (
    <main className="relative flex min-h-screen items-center justify-center overflow-hidden px-4 py-10">
      <div aria-hidden className="sahne-isigi absolute inset-0" />

      {/* Açılışta iki kanat kenarlara çekilir; sayfanın tek gösterişli hareketi. */}
      {(["left", "right"] as const).map((side) => (
        <motion.div
          key={side}
          aria-hidden
          className={`kadife pointer-events-none absolute inset-y-0 w-1/2 ${side === "left" ? "left-0 origin-left" : "right-0 origin-right"}`}
          initial={{ scaleX: 1.02 }}
          animate={{ scaleX: 0.34 }}
          transition={{ duration: 1.6, delay: 0.25, ease: [0.7, 0, 0.2, 1] }}
        />
      ))}
      <div aria-hidden className="kadife absolute inset-x-0 top-0 h-10 border-b-4 border-pirinc/70" />

      <motion.section
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.9, duration: 0.6 }}
        className="relative z-10 w-full max-w-sm"
      >
        <header className="mb-6 text-center">
          <h1 className="text-6xl">PerdeAI</h1>
          <p className="mt-2 text-duman">Akıllı sinema ve tiyatro rezervasyonu</p>
        </header>

        <div className="panel bg-koltuk/95 p-6 shadow-2xl">
          <div role="tablist" className="mb-5 grid grid-cols-2 gap-1 rounded-lg bg-salon p-1">
            {(["login", "register"] as const).map((value) => (
              <button
                key={value}
                type="button"
                role="tab"
                aria-selected={mode === value}
                onClick={() => {
                  setMode(value);
                  setError(null);
                }}
                className={`rounded-md py-2 text-sm font-semibold ${mode === value ? "bg-kenar text-isik" : "text-duman"}`}
              >
                {value === "login" ? "Giriş yap" : "Kayıt ol"}
              </button>
            ))}
          </div>

          <form onSubmit={submit} className="space-y-4">
            {mode === "register" && (
              <label className="block text-sm">
                Ad soyad
                <input className="girdi mt-1" value={fullName} onChange={(e) => setFullName(e.target.value)}
                  required minLength={2} maxLength={80} autoComplete="name" />
              </label>
            )}
            <label className="block text-sm">
              Kullanıcı adı
              <input className="girdi mt-1" value={username} onChange={(e) => setUsername(e.target.value)}
                required minLength={mode === "register" ? 3 : 1} maxLength={30} autoComplete="username"
                pattern={mode === "register" ? "[A-Za-z0-9_.]+" : undefined}
                title="İngilizce harf, rakam, nokta ve alt çizgi kullanın" />
            </label>
            <label className="block text-sm">
              Parola
              <span className="relative mt-1 block">
                <input className="girdi pr-11" type={visible ? "text" : "password"} value={password}
                  onChange={(e) => setPassword(e.target.value)} required
                  minLength={mode === "register" ? 6 : 1}
                  autoComplete={mode === "register" ? "new-password" : "current-password"} />
                <button type="button" onClick={() => setVisible(!visible)}
                  aria-label={visible ? "Parolayı gizle" : "Parolayı göster"}
                  className="absolute right-2 top-1/2 -translate-y-1/2 p-1 text-duman">
                  {visible ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </span>
            </label>

            {error && <p role="alert" className="text-sm text-rose-300">{error}</p>}

            <button type="submit" className="btn-ana w-full" disabled={busy}>
              {busy && <Loader2 size={16} className="animate-spin" />}
              {mode === "login" ? "Giriş yap" : "Hesap oluştur"}
            </button>
          </form>

          {mode === "login" && (
            <div className="mt-5 border-t border-kenar pt-4">
              <p className="mb-2 text-sm text-duman">Sunum için hazır hesaplar</p>
              <div className="grid grid-cols-2 gap-2">
                {DEMO_ACCOUNTS.map((account) => (
                  <button key={account.username} type="button" className="btn-ikincil" disabled={busy}
                    onClick={() => void authenticate(account.username, account.password)}>
                    {account.label}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </motion.section>
    </main>
  );
}
