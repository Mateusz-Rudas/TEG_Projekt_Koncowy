import { formatPrice } from "./api";
import ProductImage from "./ProductImage";
import { PRODUCTS, type Product } from "./products";

type Props = {
  category: string | null;
  query: string;
  onReturns: () => void;
  onOpen: (product: Product) => void;
};

const BENEFITS = [
  ["Darmowa dostawa", "od 200 zł"],
  ["30 dni na zwrot", "dla nieużywanych produktów"],
  ["Raty 0%", "w ofercie demonstracyjnej"],
  ["Pomoc z reklamacją", "asystent w Twoim koncie"],
];

export default function Home({ category, query, onReturns, onOpen }: Props) {
  const phrase = query.trim().toLowerCase();
  const visible = PRODUCTS.filter(
    (item) =>
      (!category || item.category === category) && item.name.toLowerCase().includes(phrase),
  );

  return (
    <>
      {!category && !phrase && (
        <>
          <section className="hero">
            <div>
              <span className="eyebrow">Zimowa wyprzedaż</span>
              <h1>Technologia, która robi różnicę</h1>
              <p>Elektronika i AGD w niższych cenach. Coś poszło nie tak? Pomożemy.</p>
              <button className="primary" onClick={onReturns}>
                Zwroty i reklamacje
              </button>
            </div>
            <div className="hero-art">
              <ProductImage kind="laptop" name="hero" />
            </div>
          </section>
          <div className="benefits">
            {BENEFITS.map(([title, text]) => (
              <div key={title}>
                <strong>{title}</strong>
                <small>{text}</small>
              </div>
            ))}
          </div>
        </>
      )}
      <h2>{phrase ? "Wyniki wyszukiwania" : (category ?? "Polecane produkty")}</h2>
      {visible.length === 0 && <p className="muted">Brak produktów.</p>}
      <div className="grid">
        {visible.map((item) => (
          <article className="card" key={item.name}>
            <button className="card-link" onClick={() => onOpen(item)}>
              <span className="stage">
                <ProductImage kind={item.kind} name={item.name} />
              </span>
              <span className="tag">{item.category}</span>
              <strong>{item.name}</strong>
              <small>{item.info}</small>
            </button>
            <div className="buy">
              <strong>{formatPrice(item.price)}</strong>
              <button className="primary" disabled>
                Do koszyka
              </button>
            </div>
          </article>
        ))}
      </div>
    </>
  );
}
