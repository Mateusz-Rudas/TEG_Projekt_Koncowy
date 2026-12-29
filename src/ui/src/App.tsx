import { useEffect, useState } from "react";
import Account from "./Account";
import { getOrders, getTickets, type Order, type Ticket } from "./api";
import Home from "./Home";
import ProductPage from "./ProductPage";
import { CATEGORIES, type Product } from "./products";

export type Tab = "orders" | "claims" | "new" | "profile";

export default function App() {
  const [tab, setTab] = useState<Tab | null>(null); // null: strona główna
  const [orders, setOrders] = useState<Order[]>([]);
  const [selected, setSelected] = useState<Order | null>(null);
  const [error, setError] = useState("");
  const [category, setCategory] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [expanded, setExpanded] = useState<string | null>(null);
  const [product, setProduct] = useState<Product | null>(null);
  const [session, setSession] = useState(0); // nowa liczba to nowa rozmowa

  function refreshTickets() {
    getTickets()
      .then(setTickets)
      .catch(() => setError("Nie udało się pobrać zgłoszeń."));
  }

  useEffect(() => {
    refreshTickets();
    getOrders()
      .then(setOrders)
      .catch(() => setError("Brak połączenia z backendem (port 8000)."));
  }, []);

  // Zgłoszenie z czatu powstaje w osobnej aplikacji, więc odświeżamy listę, gdy czat jest otwarty.
  useEffect(() => {
    if (tab === null) return;
    refreshTickets();
    if (tab !== "new") return;
    const timer = setInterval(refreshTickets, 4000);
    return () => clearInterval(timer);
  }, [tab]);

  function showProducts(next: string | null) {
    setCategory(next);
    setQuery("");
    setProduct(null);
    setTab(null);
  }

  function startClaim(order: Order | null) {
    setSelected(order);
    setSession((value) => value + 1);
    setTab("new");
  }

  function openProduct(next: Product | null) {
    setProduct(next);
    window.scrollTo({ top: 0 });
  }

  return (
    <>
      <div className="demo-bar">Sklep fikcyjny, wersja demonstracyjna projektu studenckiego</div>
      <header>
        <button className="logo" onClick={() => showProducts(null)}>
          KMS<span>elektro</span>
        </button>
        <input
          className="search"
          placeholder="Czego szukasz?"
          aria-label="Szukaj"
          value={query}
          onChange={(event) => {
            setQuery(event.target.value);
            setCategory(null);
            setProduct(null);
            setTab(null);
          }}
        />
        <nav>
          <button onClick={() => setTab("orders")}>Moje konto</button>
          <span>Koszyk</span>
        </nav>
      </header>
      <div className="categories">
        {CATEGORIES.map((name) => (
          <button
            key={name}
            className={tab === null && category === name ? "active" : ""}
            onClick={() => showProducts(name)}
          >
            {name}
          </button>
        ))}
      </div>
      <main>
        {error && <p className="error">{error}</p>}
        {tab === null && !product && (
          <Home
            category={category}
            query={query}
            onReturns={() => startClaim(null)}
            onOpen={openProduct}
          />
        )}
        {tab === null && product && (
          <ProductPage
            product={product}
            order={orders.find((order) => order.product.startsWith(product.name))}
            onBack={() => openProduct(null)}
            onClaim={startClaim}
          />
        )}
        <Account
          tab={tab}
          onTab={setTab}
          orders={orders}
          tickets={tickets}
          onTicketsChange={refreshTickets}
          selected={selected}
          onStartClaim={startClaim}
          session={session}
          expanded={expanded}
          onExpand={setExpanded}
        />
      </main>
      <footer>© KMS Elektro. Asystent nie udziela porad prawnych.</footer>
    </>
  );
}
