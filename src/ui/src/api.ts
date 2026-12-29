import type { Kind } from "./ProductImage";

export type Order = {
  id: string;
  product: string;
  kind: Kind;
  price: number;
  delivered: string | null;
  sealed_media: boolean;
  days_left: number | null;
};

export type Ticket = {
  number: string;
  order_id: string;
  product: string;
  created: string;
  status: "przyjęte" | "w trakcie" | "rozpatrzone" | "wycofane";
  title: string;
  explanation: string;
  description: string;
  preference: string;
  deadline: string | null;
  sources: string[];
  comments: string[];
};

async function request<T>(path: string, body?: unknown): Promise<T> {
  const response = await fetch(`/api${path}`, {
    method: body ? "POST" : "GET",
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!response.ok) throw new Error(`Błąd serwera: ${response.status}`);
  return response.json();
}

export const getOrders = () => request<Order[]>("/orders");
export const getTickets = () => request<Ticket[]>("/tickets");
export const addComment = (number: string, text: string) =>
  request<Ticket>(`/tickets/${number}/comments`, { text });
export const withdrawTicket = (number: string) =>
  request<Ticket>(`/tickets/${number}/withdraw`, {});

export const formatDate = (value: string | null) =>
  value ? new Date(`${value}T12:00:00`).toLocaleDateString("pl-PL") : "w drodze";

export const formatPrice = (value: number) =>
  value.toLocaleString("pl-PL", { style: "currency", currency: "PLN" });
