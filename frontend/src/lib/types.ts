// Arka uçtaki DTO'ların (app/schemas/dto.py) TypeScript karşılıkları.
export type Category = "cinema" | "theatre";
export type Zone = "economy" | "vip" | "standard";
export type StrategyKey = "optimal_center" | "economic";

export interface User {
  id: number;
  username: string;
  full_name: string;
  role: "admin" | "customer";
}

export interface AuthResponse {
  token: string;
  user: User;
}

export interface EventItem {
  id: number;
  title: string;
  category: Category;
  genre: string;
  description: string;
  venue: string;
  starts_at: string;
  duration_min: number;
  base_price: number;
  rating: number;
  tags: string[];
  poster_color: string;
  is_active: boolean;
  price_from: number;
  pricing_name: string;
  sold_seats: number;
  available_seats: number;
}

export type EventInput = Pick<
  EventItem,
  | "title" | "category" | "genre" | "description" | "venue" | "starts_at"
  | "duration_min" | "base_price" | "rating" | "tags" | "poster_color" | "is_active"
>;

export interface Seat {
  code: string;
  row: string;
  number: number;
  zone: Zone;
  zone_label: string;
  price: number;
  occupied: boolean;
}

export interface SeatMapData {
  event_id: number;
  rows: number;
  seats_per_row: number;
  pricing_name: string;
  seats: Seat[];
}

export interface SeatSuggestion {
  strategy: StrategyKey;
  strategy_label: string;
  seats: string[];
  adjacent: boolean;
  total_price: number;
}

export interface Quote {
  pricing_name: string;
  prices: Record<string, number>;
  total_price: number;
}

export interface PaymentInfo {
  card_holder: string;
  card_number: string;
  expiry: string;
  cvv: string;
}

export interface Ticket {
  ticket_code: string;
  seat_code: string;
  price: number;
  type_label: string;
  entry_note: string;
  qr_code: string | null;
  checked_in_at: string | null;
}

export interface Booking {
  id: number;
  code: string;
  status: "confirmed" | "cancelled";
  event_id: number;
  event_title: string;
  category: Category;
  venue: string;
  starts_at: string;
  seats: string[];
  total_price: number;
  pricing_name: string;
  payment_reference: string;
  card_last4: string;
  created_at: string;
  customer_name: string;
  tickets: Ticket[];
}

export interface Recommendation {
  event: EventItem;
  score: number;
  reasons: string[];
}

export interface Stats {
  total_revenue: number;
  tickets_sold: number;
  checked_in: number;
  active_events: number;
  customers: number;
  events: { event_id: number; title: string; sold: number; occupancy: number; revenue: number }[];
  categories: { category: Category; tickets: number; revenue: number }[];
  daily: { date: string; tickets: number; revenue: number }[];
}

export interface CheckInResult {
  message: string;
  ticket_code: string;
  seat_code: string;
  event_title: string;
  customer_name: string;
  checked_in_at: string;
}
