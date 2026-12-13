import { Loader2 } from "lucide-react";

export function Loading({ label = "Yükleniyor" }: { label?: string }) {
  return (
    <p role="status" className="flex items-center justify-center gap-3 py-16 text-duman">
      <Loader2 className="animate-spin" size={20} /> {label}
    </p>
  );
}

export function ErrorBox({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div role="alert" className="panel mx-auto my-10 max-w-md p-6 text-center">
      <p className="text-rose-300">{message}</p>
      {onRetry && (
        <button type="button" className="btn-ikincil mt-4" onClick={onRetry}>
          Tekrar dene
        </button>
      )}
    </div>
  );
}
