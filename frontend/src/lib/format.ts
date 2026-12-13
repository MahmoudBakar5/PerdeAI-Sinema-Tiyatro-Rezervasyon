import type { Category } from "./types";

const money = new Intl.NumberFormat("tr-TR", {
  style: "currency", currency: "TRY", maximumFractionDigits: 0,
});
const longDate = new Intl.DateTimeFormat("tr-TR", {
  day: "numeric", month: "long", weekday: "long", hour: "2-digit", minute: "2-digit",
});
const shortDate = new Intl.DateTimeFormat("tr-TR", { day: "numeric", month: "short" });

export const formatPrice = (value: number): string => money.format(value);
export const formatDateTime = (iso: string): string => longDate.format(new Date(iso));
export const formatDay = (isoDate: string): string =>
  shortDate.format(new Date(`${isoDate}T00:00:00`));

export const CATEGORY_LABELS: Record<Category, string> = { cinema: "Sinema", theatre: "Tiyatro" };
/** Grafiklerde kategori renkleri (koyu yüzeyde renk körlüğü testinden geçti). */
export const CATEGORY_COLORS: Record<Category, string> = { cinema: "#7d6fe0", theatre: "#c4761f" };
