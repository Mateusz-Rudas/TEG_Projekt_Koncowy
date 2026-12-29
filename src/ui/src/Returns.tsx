import type { Order } from "./api";

type Props = {
  order: Order | null; // null: asystent sam zapyta, o które zamówienie chodzi
  session: number; // nowa liczba to nowa rozmowa
};

// Czat to osobna aplikacja w Streamlit (src/chat), dostępna pod /chat przez proxy.
export default function Returns({ order, session }: Props) {
  const query = order ? `&order=${encodeURIComponent(order.id)}` : "";

  return (
    <>
      <h2>Nowe zgłoszenie</h2>
      <iframe
        key={session}
        className="chat-frame"
        title="Czat z asystentem KMS"
        src={`/chat/?embed=true&embed_options=light_theme${query}`}
      />
    </>
  );
}
