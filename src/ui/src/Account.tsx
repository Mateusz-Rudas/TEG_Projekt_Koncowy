import { formatDate, formatPrice, type Order, type Ticket } from "./api";
import type { Tab } from "./App";
import Claims, { isOpen } from "./Claims";
import ProductImage from "./ProductImage";
import Returns from "./Returns";

type Props = {
  tab: Tab | null;
  onTab: (tab: Tab) => void;
  orders: Order[];
  tickets: Ticket[];
  onTicketsChange: () => void;
  selected: Order | null;
  onStartClaim: (order: Order | null) => void;
  session: number;
  expanded: string | null;
  onExpand: (number: string | null) => void;
};

const TABS: [Tab, string][] = [
  ["orders", "Zamówienia"],
  ["claims", "Zgłoszenia"],
  ["profile", "Moje dane"],
];

export default function Account(props: Props) {
  const { tab, onTab, orders, tickets } = props;
  const openCount = tickets.filter(isOpen).length;

  const startClaim = props.onStartClaim;

  function showTicket(number: string) {
    props.onExpand(number);
    onTab("claims");
  }

  // Panel tylko ukrywamy, żeby rozmowa nie przepadała po zmianie zakładki.
  return (
    <div className="account" hidden={tab === null}>
      <aside>
        <p className="hello">Cześć, Anno!</p>
        {TABS.map(([id, label]) => (
          <button
            key={id}
            className={tab === id || (tab === "new" && id === "claims") ? "active" : ""}
            onClick={() => onTab(id)}
          >
            {label}
            {id === "claims" && openCount > 0 && <span className="badge">{openCount}</span>}
          </button>
        ))}
      </aside>
      <section className="content">
        {tab === "orders" && (
          <>
            <h2>Moje zamówienia</h2>
            {orders.map((order) => {
              const ticket = tickets.find((t) => t.order_id === order.id && isOpen(t));
              return (
                <div className="order" key={order.id}>
                  <span className="thumb">
                    <ProductImage kind={order.kind} name={order.product} />
                  </span>
                  <div>
                    <strong>{order.product}</strong>
                    <small>
                      {order.id} ·{" "}
                      {order.delivered
                        ? `dostarczone ${formatDate(order.delivered)}`
                        : "w drodze"}
                    </small>
                    {order.days_left !== null && (
                      <small className="days">
                        Na odstąpienie od umowy:{" "}
                        {order.days_left === 0 ? "ostatni dzień" : `jeszcze ${order.days_left} dni`}
                        {order.sealed_media && " (dla nieotwartego opakowania)"}
                      </small>
                    )}
                  </div>
                  <span>{formatPrice(order.price)}</span>
                  {ticket ? (
                    <button onClick={() => showTicket(ticket.number)}>
                      Zgłoszenie {ticket.number}
                    </button>
                  ) : (
                    <button onClick={() => startClaim(order)}>Zwróć lub reklamuj</button>
                  )}
                </div>
              );
            })}
          </>
        )}
        <div hidden={tab !== "new"}>
          <Returns order={props.selected} session={props.session} />
        </div>
        {tab === "claims" && (
          <Claims
            tickets={tickets}
            expanded={props.expanded}
            onExpand={props.onExpand}
            onChange={props.onTicketsChange}
            onNew={() => startClaim(null)}
          />
        )}
        {tab === "profile" && (
          <>
            <h2>Moje dane</h2>
            <p className="muted">Konto fikcyjne, bez logowania.</p>
            <dl>
              <dt>Imię i nazwisko</dt>
              <dd>Anna Przykładowa</dd>
              <dt>E-mail</dt>
              <dd>anna@example.com</dd>
              <dt>Telefon</dt>
              <dd>000 000 000</dd>
              <dt>Adres dostawy</dt>
              <dd>ul. Przykładowa 1, 00-000 Miasto</dd>
            </dl>
          </>
        )}
      </section>
    </div>
  );
}
