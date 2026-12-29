import { formatPrice, type Order } from "./api";
import ProductImage, { type Kind } from "./ProductImage";
import type { Product } from "./products";

// Fikcyjne opisy do demo, wspólne dla rodzaju produktu.
const DETAILS: Record<Kind, [description: string, features: string[]]> = {
  tv: ["Ostry obraz i wygodne aplikacje do filmów.", ["HDR", "3 złącza HDMI", "Wi-Fi"]],
  laptop: ["Lekki komputer do pracy i nauki.", ["Matryca Full HD", "USB-C", "Podświetlana klawiatura"]],
  phone: ["Smartfon z jasnym ekranem i pojemną baterią.", ["5G", "NFC", "Szybkie ładowanie"]],
  headphones: ["Wygodne słuchawki na długie godziny.", ["Miękkie nauszniki", "Mikrofon", "Etui"]],
  speaker: ["Mały głośnik z mocnym dźwiękiem.", ["Bluetooth", "Odporność na zachlapanie", "USB-C"]],
  watch: ["Zegarek, który liczy kroki i treningi.", ["Wodoodporność", "Powiadomienia", "7 dni pracy"]],
  coffee: ["Kawa jak z kawiarni jednym przyciskiem.", ["Ciśnienie 15 barów", "Spieniacz", "Filtr wody"]],
  washer: ["Cicha pralka z programami szybkimi.", ["Opóźniony start", "Program parowy", "Blokada dziecięca"]],
  fridge: ["Pojemna lodówka bez szronu.", ["No Frost", "Szuflada świeżości", "Alarm drzwi"]],
  vacuum: ["Odkurzacz bez kabla do całego mieszkania.", ["45 minut pracy", "Stacja ścienna", "Filtr HEPA"]],
  console: ["Kontroler do długich rozgrywek.", ["Wibracje", "Bezprzewodowy", "Gniazdo słuchawek"]],
  monitor: ["Płynny obraz do gier i pracy.", ["Regulacja wysokości", "HDMI i DisplayPort", "Tryb nocny"]],
  software: ["Edytor tekstu, arkusz i prezentacje.", ["Licencja na 1 urządzenie", "Płyta w pudełku"]],
};

type Props = {
  product: Product;
  order?: Order; // jeśli klient ma ten produkt w zamówieniach
  onBack: () => void;
  onClaim: (order: Order) => void;
};

export default function ProductPage({ product, order, onBack, onClaim }: Props) {
  const [description, features] = DETAILS[product.kind];
  return (
    <>
      <button className="link back" onClick={onBack}>
        Wróć do listy produktów
      </button>
      <article className="product-page">
        <div className="stage">
          <ProductImage kind={product.kind} name={product.name} />
        </div>
        <div>
          <span className="tag">{product.category}</span>
          <h1>{product.name}</h1>
          <p className="muted">{product.info}</p>
          <p className="big-price">{formatPrice(product.price)}</p>
          <button className="primary" disabled>
            Do koszyka
          </button>
          <p>{description}</p>
          <ul>
            {features.map((feature) => (
              <li key={feature}>{feature}</li>
            ))}
          </ul>
          <p className="muted">30 dni na zwrot nieużywanego towaru. Dane produktu są fikcyjne.</p>
          {order && (
            <div className="owned">
              <span>Ten produkt jest w Twoich zamówieniach ({order.id}).</span>
              <button onClick={() => onClaim(order)}>Zgłoś problem</button>
            </div>
          )}
        </div>
      </article>
    </>
  );
}
