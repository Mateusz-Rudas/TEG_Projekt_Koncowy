import { useState } from "react";
import { addComment, formatDate, withdrawTicket, type Ticket } from "./api";

type Filter = "open" | "closed" | "all";

const FILTERS: [Filter, string][] = [
  ["open", "Otwarte"],
  ["closed", "Zamknięte"],
  ["all", "Wszystkie"],
];

export const isOpen = (ticket: Ticket) =>
  ticket.status === "przyjęte" || ticket.status === "w trakcie";

type Props = {
  tickets: Ticket[];
  expanded: string | null;
  onExpand: (number: string | null) => void;
  onChange: () => void;
  onNew: () => void;
};

export default function Claims({ tickets, expanded, onExpand, onChange, onNew }: Props) {
  const [filter, setFilter] = useState<Filter>("all");
  const visible = tickets.filter(
    (ticket) => filter === "all" || isOpen(ticket) === (filter === "open"),
  );

  return (
    <>
      <div className="section-head">
        <h2>Moje zgłoszenia</h2>
        <button className="primary" onClick={onNew}>
          Nowe zgłoszenie
        </button>
      </div>
      <div className="options">
        {FILTERS.map(([id, label]) => (
          <button
            key={id}
            className={`chip ${filter === id ? "selected" : ""}`}
            onClick={() => setFilter(id)}
          >
            {label}
          </button>
        ))}
      </div>
      {visible.length === 0 && <p className="muted">Brak zgłoszeń w tym widoku.</p>}
      {visible.map((ticket) => (
        <article className="claim" key={ticket.number}>
          <button
            className="claim-row"
            aria-expanded={expanded === ticket.number}
            onClick={() => onExpand(expanded === ticket.number ? null : ticket.number)}
          >
            <span>
              <strong>{ticket.product}</strong>
              <small>
                {ticket.number} · {ticket.order_id} · {formatDate(ticket.created)}
              </small>
            </span>
            <span className={`status ${isOpen(ticket) ? "open" : "closed"}`}>{ticket.status}</span>
          </button>
          {expanded === ticket.number && <Details ticket={ticket} onChange={onChange} />}
        </article>
      ))}
    </>
  );
}

function Details({ ticket, onChange }: { ticket: Ticket; onChange: () => void }) {
  const [comment, setComment] = useState("");
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState("");

  async function run(action: Promise<unknown>) {
    setError("");
    try {
      await action;
      setComment("");
      setConfirming(false);
      onChange();
    } catch {
      setError("Nie udało się zapisać zmiany.");
    }
  }

  return (
    <div className="claim-details">
      <h3>{ticket.title}</h3>
      <p>{ticket.explanation}</p>
      <dl>
        <dt>Twój opis</dt>
        <dd>{ticket.description || "brak"}</dd>
        {ticket.preference && (
          <>
            <dt>Preferencja</dt>
            <dd>{ticket.preference}</dd>
          </>
        )}
        {ticket.deadline && (
          <>
            <dt>Termin</dt>
            <dd>{formatDate(ticket.deadline)}</dd>
          </>
        )}
        {ticket.sources.length > 0 && (
          <>
            <dt>Źródła (do weryfikacji)</dt>
            <dd>{ticket.sources.join("; ")}</dd>
          </>
        )}
      </dl>
      {ticket.comments.map((text, index) => (
        <p className="comment" key={index}>
          {text}
        </p>
      ))}
      {isOpen(ticket) && (
        <>
          <form
            className="comment-form"
            onSubmit={(event) => {
              event.preventDefault();
              if (comment.trim()) void run(addComment(ticket.number, comment.trim()));
            }}
          >
            <input
              value={comment}
              maxLength={500}
              onChange={(event) => setComment(event.target.value)}
              placeholder="Dopisz informację do zgłoszenia"
              aria-label="Komentarz"
            />
            <button>Dodaj</button>
          </form>
          {confirming ? (
            <div className="options">
              <span>Na pewno wycofać zgłoszenie?</span>
              <button className="danger" onClick={() => void run(withdrawTicket(ticket.number))}>
                Tak, wycofaj
              </button>
              <button onClick={() => setConfirming(false)}>Anuluj</button>
            </div>
          ) : (
            <button className="link" onClick={() => setConfirming(true)}>
              Wycofaj zgłoszenie
            </button>
          )}
        </>
      )}
      {error && <p className="error">{error}</p>}
    </div>
  );
}
