import type { Kind } from "./ProductImage";

export type Product = { name: string; category: string; kind: Kind; price: number; info: string };

export const CATEGORIES = ["Telewizory", "Komputery", "Smartfony", "AGD", "Audio", "Gaming"];

const product = (category: string, kind: Kind, name: string, info: string, price: number) => ({
  category,
  kind,
  name,
  info,
  price,
});

export const PRODUCTS: Product[] = [
  product("Telewizory", "tv", "Telewizor Lumen 55 cali", "4K, 60 Hz", 2199),
  product("Komputery", "laptop", "Laptop Vertex 15", "16 GB RAM, 512 GB SSD", 3499),
  product("Smartfony", "phone", "Smartfon Pulse 8", "128 GB, ekran 6,4 cala", 1599),
  product("Audio", "headphones", "Słuchawki Nimbus Pro", "Bluetooth, redukcja szumów", 449),
  product("AGD", "coffee", "Ekspres Aroma 300", "ciśnieniowy, spieniacz", 1299),
  product("AGD", "washer", "Pralka Hydra 8 kg", "1400 obr./min", 1899),
  product("Gaming", "console", "Kontroler Orion X", "bezprzewodowy", 279),
  product("Telewizory", "tv", "Telewizor Lumen 65 cali", "4K, 120 Hz", 3899),
  product("AGD", "fridge", "Lodówka Polar 340 l", "No Frost", 2399),
  product("Komputery", "monitor", "Monitor Clarity 27 cali", "QHD, 144 Hz", 1149),
  product("Smartfony", "phone", "Smartfon Pulse 8 Pro", "256 GB, trzy aparaty", 2699),
  product("Audio", "speaker", "Głośnik Echo Mini", "przenośny, 20 godzin", 229),
  product("Smartfony", "watch", "Smartwatch Orbit S", "GPS, pomiar tętna", 799),
  product("AGD", "vacuum", "Odkurzacz Breeze V9", "bezprzewodowy", 999),
  product("Komputery", "laptop", "Laptop Vertex 13 Air", "8 GB RAM, 1,1 kg", 2999),
  product("Gaming", "monitor", "Monitor Strike 32 cale", "zakrzywiony, 165 Hz", 1699),
  product("Komputery", "software", "Pakiet biurowy", "pudełko z płytą", 299),
  product("Audio", "headphones", "Słuchawki Studio One", "przewodowe", 189),
];
