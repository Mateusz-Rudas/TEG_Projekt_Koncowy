export type Kind =
  | "tv"
  | "laptop"
  | "phone"
  | "headphones"
  | "speaker"
  | "watch"
  | "coffee"
  | "washer"
  | "fridge"
  | "vacuum"
  | "console"
  | "monitor"
  | "software";

// Zdjęcia wygenerowane przez AI (ElevenLabs, model gpt-image-2.5-sunburst), pliki w public/products.
const PHOTOS: Record<string, string> = {
  "Telewizor Lumen 55 cali": "tv-lumen-55",
  "Telewizor Lumen 65 cali": "tv-lumen-65",
  "Laptop Vertex 15": "laptop-vertex-15",
  "Laptop Vertex 13 Air": "laptop-vertex-13-air",
  "Smartfon Pulse 8": "phone-pulse-8",
  "Smartfon Pulse 8 Pro": "phone-pulse-8-pro",
  "Słuchawki Nimbus Pro": "headphones-nimbus-pro",
  "Słuchawki Studio One": "headphones-studio-one",
  "Głośnik Echo Mini": "speaker-echo-mini",
  "Smartwatch Orbit S": "watch-orbit-s",
  "Ekspres Aroma 300": "coffee-aroma-300",
  "Pralka Hydra 8 kg": "washer-hydra-8",
  "Lodówka Polar 340 l": "fridge-polar-340",
  "Odkurzacz Breeze V9": "vacuum-breeze-v9",
  "Kontroler Orion X": "controller-orion-x",
  "Monitor Clarity 27 cali": "monitor-clarity-27",
  "Monitor Strike 32 cale": "monitor-strike-32",
  "Pakiet biurowy": "software-office",
  // Zamówienia z mocka sklepu nazywają te produkty trochę inaczej.
  "Ekspres do kawy Aroma 300": "coffee-aroma-300",
  "Pakiet biurowy (pudełko z płytą)": "software-office",
};

// Zdjęcie zastępcze dla produktu spoza listy.
const FALLBACK: Record<Kind, string> = {
  tv: "tv-lumen-55",
  laptop: "laptop-vertex-15",
  phone: "phone-pulse-8",
  headphones: "headphones-nimbus-pro",
  speaker: "speaker-echo-mini",
  watch: "watch-orbit-s",
  coffee: "coffee-aroma-300",
  washer: "washer-hydra-8",
  fridge: "fridge-polar-340",
  vacuum: "vacuum-breeze-v9",
  console: "controller-orion-x",
  monitor: "monitor-clarity-27",
  software: "software-office",
};

export default function ProductImage({ kind, name = "" }: { kind: Kind; name?: string }) {
  return <img className="product-image" src={`/products/${PHOTOS[name] ?? FALLBACK[kind]}.jpg`} alt="" />;
}
