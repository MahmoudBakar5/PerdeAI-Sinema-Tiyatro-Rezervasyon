import type { Category } from "../lib/types";

interface Props {
  title: string;
  category: Category;
  genre: string;
  color: string;
  className?: string;
}

/** Görsel dosyasına ihtiyaç duymayan tipografik afiş.
 *  Sinema: film şeridi delikleri, tiyatro: perde kıvrımları. */
export function Poster({ title, category, genre, color, className = "" }: Props) {
  const texture =
    category === "cinema"
      ? "radial-gradient(circle at 30% 15%, rgba(255,255,255,.22), transparent 45%)"
      : "repeating-linear-gradient(90deg, rgba(0,0,0,.38) 0, rgba(255,255,255,.08) 18px, rgba(0,0,0,.38) 36px)";

  return (
    <div
      className={`relative flex flex-col justify-end overflow-hidden p-4 ${className}`}
      style={{ background: `${texture}, linear-gradient(160deg, ${color}, #170d1b 92%)` }}
    >
      {category === "cinema" && (
        <div
          aria-hidden
          className="absolute inset-y-0 right-2 w-3 opacity-60"
          style={{ background: "repeating-linear-gradient(180deg, #120b14 0 10px, transparent 10px 20px)" }}
        />
      )}
      <p className="font-afis text-2xl leading-tight text-isik drop-shadow">{title}</p>
      <p className="mt-1 text-sm text-isik/75">{genre}</p>
    </div>
  );
}
