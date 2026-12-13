import type {
  AuthResponse, Booking, Category, CheckInResult, EventInput, EventItem, PaymentInfo,
  Quote, Recommendation, SeatMapData, SeatSuggestion, Stats, StrategyKey, User,
} from "./types";

const TOKEN_KEY = "perdeai_token";

export const tokenStore = {
  get(): string | null {
    try {
      return localStorage.getItem(TOKEN_KEY);
    } catch {
      return null;
    }
  },
  set(token: string | null): void {
    try {
      if (token) localStorage.setItem(TOKEN_KEY, token);
      else localStorage.removeItem(TOKEN_KEY);
    } catch {
      /* Depolama kapalıysa oturum yalnızca bu sekmede, bellekte tutulur. */
    }
    memoryToken = token;
  },
};

let memoryToken: string | null = tokenStore.get();
let onUnauthorized: () => void = () => {};

export function setUnauthorizedHandler(handler: () => void): void {
  onUnauthorized = handler;
}

export class ApiError extends Error {
  constructor(message: string, readonly status: number) {
    super(message);
  }
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const headers: Record<string, string> = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (memoryToken) headers.Authorization = `Bearer ${memoryToken}`;

  let response: Response;
  try {
    response = await fetch(`/api${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError("Sunucuya ulaşılamıyor. Arka ucun çalıştığından emin olun.", 0);
  }

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    if (response.status === 401 && path !== "/auth/login") onUnauthorized();
    const detail = typeof data?.detail === "string" ? data.detail : null;
    throw new ApiError(
      detail ?? "Sunucuya ulaşılamıyor. Arka ucun çalıştığından emin olun.",
      response.status,
    );
  }
  return data as T;
}

export const errorMessage = (error: unknown): string =>
  error instanceof Error ? error.message : "Beklenmeyen bir hata oluştu.";

export const api = {
  login: (username: string, password: string) =>
    request<AuthResponse>("POST", "/auth/login", { username, password }),
  register: (username: string, full_name: string, password: string) =>
    request<AuthResponse>("POST", "/auth/register", { username, full_name, password }),
  me: () => request<User>("GET", "/auth/me"),

  events: (category?: Category) =>
    request<EventItem[]>("GET", category ? `/events?category=${category}` : "/events"),
  event: (id: number) => request<EventItem>("GET", `/events/${id}`),
  seats: (id: number) => request<SeatMapData>("GET", `/events/${id}/seats`),
  suggestSeats: (id: number, count: number, strategy: StrategyKey) =>
    request<SeatSuggestion>("POST", `/events/${id}/seat-suggestion`, { count, strategy }),
  recommend: (query: string) => request<Recommendation[]>("POST", "/recommendations", { query }),

  quote: (event_id: number, seat_codes: string[]) =>
    request<Quote>("POST", "/bookings/quote", { event_id, seat_codes }),
  book: (event_id: number, seat_codes: string[], payment: PaymentInfo) =>
    request<Booking>("POST", "/bookings", { event_id, seat_codes, payment }),
  myBookings: () => request<Booking[]>("GET", "/bookings/me"),
  cancelBooking: (id: number) => request<Booking>("POST", `/bookings/${id}/cancel`),

  stats: () => request<Stats>("GET", "/admin/stats"),
  adminEvents: () => request<EventItem[]>("GET", "/admin/events"),
  createEvent: (data: EventInput) => request<EventItem>("POST", "/admin/events", data),
  updateEvent: (id: number, data: EventInput) =>
    request<EventItem>("PUT", `/admin/events/${id}`, data),
  deleteEvent: (id: number) => request<{ message: string }>("DELETE", `/admin/events/${id}`),
  adminBookings: () => request<Booking[]>("GET", "/admin/bookings"),
  checkIn: (code: string) => request<CheckInResult>("POST", "/admin/check-in", { code }),
};
