import { CalendarCheck, DoorOpen, Ticket, Users, Wallet, type LucideIcon } from "lucide-react";
import type { ReactNode } from "react";
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { ErrorBox, Loading } from "../../components/Status";
import { api } from "../../lib/api";
import { CATEGORY_COLORS, CATEGORY_LABELS, formatDay, formatPrice } from "../../lib/format";
import { useAsync } from "../../lib/useAsync";
import type { Category } from "../../lib/types";

const AXIS = { stroke: "#b3a4b5", fontSize: 12, tickLine: false } as const;
const TOOLTIP = {
  cursor: { fill: "rgba(244,237,228,.06)" },
  contentStyle: { background: "#120b14", border: "1px solid #382a3e", borderRadius: 8 },
  labelStyle: { color: "#f4ede4" },
  itemStyle: { color: "#f4ede4" },
} as const;

export function Overview() {
  const { data, error, reload } = useAsync(
    () => Promise.all([api.stats(), api.adminEvents()]),
    [],
  );
  if (error) return <ErrorBox message={error} onRetry={reload} />;
  if (!data) return <Loading />;

  const [stats, events] = data;
  const categoryOf = new Map<number, Category>(events.map((event) => [event.id, event.category]));
  const daily = stats.daily.map((day) => ({ ...day, label: formatDay(day.date) }));
  const byEvent = [...stats.events].sort((a, b) => b.revenue - a.revenue);

  const tiles: [string, string, LucideIcon][] = [
    ["Toplam gelir", formatPrice(stats.total_revenue), Wallet],
    ["Satılan bilet", String(stats.tickets_sold), Ticket],
    ["Giriş yapan", String(stats.checked_in), DoorOpen],
    ["Yaklaşan etkinlik", String(stats.active_events), CalendarCheck],
    ["Kayıtlı müşteri", String(stats.customers), Users],
  ];

  return (
    <div className="space-y-5">
      <dl className="grid grid-cols-2 gap-3 md:grid-cols-5">
        {tiles.map(([label, value, Icon]) => (
          <div key={label} className="panel p-4 last:col-span-2 md:last:col-span-1">
            <dt className="flex items-center gap-2 text-sm text-duman"><Icon size={15} />{label}</dt>
            <dd className="mt-2 text-2xl font-bold">{value}</dd>
          </div>
        ))}
      </dl>

      <div className="grid gap-5 lg:grid-cols-2">
        <ChartPanel title="Son 7 günün satış geliri">
          <BarChart data={daily} margin={{ left: 8 }}>
            <CartesianGrid stroke="#382a3e" vertical={false} />
            <XAxis dataKey="label" {...AXIS} />
            <YAxis {...AXIS} axisLine={false} tickFormatter={formatPrice} width={60} />
            <Tooltip {...TOOLTIP} formatter={(value: number) => [formatPrice(value), "Gelir"]} />
            <Bar dataKey="revenue" fill="#e8b04b" radius={[4, 4, 0, 0]} maxBarSize={36} />
          </BarChart>
        </ChartPanel>

        <ChartPanel title="Etkinliğe göre gelir" legend>
          <BarChart data={byEvent} layout="vertical" margin={{ left: 8, right: 16 }}>
            <CartesianGrid stroke="#382a3e" horizontal={false} />
            <XAxis type="number" {...AXIS} tickFormatter={formatPrice} />
            <YAxis type="category" dataKey="title" {...AXIS} axisLine={false} width={180}
              tickFormatter={(title: string) => (title.length > 24 ? `${title.slice(0, 23)}…` : title)} />
            <Tooltip {...TOOLTIP} formatter={(value: number) => [formatPrice(value), "Gelir"]} />
            <Bar dataKey="revenue" radius={[0, 4, 4, 0]} maxBarSize={18}>
              {byEvent.map((row) => (
                <Cell key={row.event_id} fill={CATEGORY_COLORS[categoryOf.get(row.event_id) ?? "cinema"]} />
              ))}
            </Bar>
          </BarChart>
        </ChartPanel>
      </div>

      <div className="grid gap-5 lg:grid-cols-[2fr_1fr]">
        <section className="panel overflow-x-auto p-4">
          <h2 className="mb-3 text-xl">Doluluk oranları</h2>
          <table className="w-full min-w-[28rem] text-sm">
            <thead className="text-left text-duman">
              <tr><th className="pb-2 font-medium">Etkinlik</th><th className="pb-2 font-medium">Bilet</th>
                <th className="pb-2 font-medium">Doluluk</th><th className="pb-2 text-right font-medium">Gelir</th></tr>
            </thead>
            <tbody>
              {stats.events.map((row) => (
                <tr key={row.event_id} className="border-t border-kenar">
                  <td className="py-2 pr-3">{row.title}</td>
                  <td>{row.sold}</td>
                  <td>
                    <span className="flex items-center gap-2">
                      <span className="h-2 w-24 rounded bg-kenar">
                        <span className="block h-2 rounded bg-pirinc" style={{ width: `${row.occupancy}%` }} />
                      </span>
                      %{row.occupancy}
                    </span>
                  </td>
                  <td className="text-right tabular-nums">{formatPrice(row.revenue)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>

        <section className="panel p-4">
          <h2 className="mb-3 text-xl">Kategoriler</h2>
          <ul className="space-y-4">
            {stats.categories.map((row) => (
              <li key={row.category} className="flex items-center gap-3">
                <span className="h-10 w-2 rounded" style={{ background: CATEGORY_COLORS[row.category] }} />
                <span className="flex-1">
                  <span className="block font-semibold">{CATEGORY_LABELS[row.category]}</span>
                  <span className="block text-sm text-duman">{row.tickets} bilet</span>
                </span>
                <span className="font-bold">{formatPrice(row.revenue)}</span>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </div>
  );
}

function ChartPanel({ title, legend, children }: { title: string; legend?: boolean; children: ReactNode }) {
  return (
    <section className="panel p-4">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-xl">{title}</h2>
        {legend && (
          <ul className="flex gap-3 text-sm text-duman">
            {(Object.keys(CATEGORY_LABELS) as Category[]).map((key) => (
              <li key={key} className="flex items-center gap-1.5">
                <span className="h-3 w-3 rounded-sm" style={{ background: CATEGORY_COLORS[key] }} />
                {CATEGORY_LABELS[key]}
              </li>
            ))}
          </ul>
        )}
      </div>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">{children as React.ReactElement}</ResponsiveContainer>
      </div>
    </section>
  );
}
