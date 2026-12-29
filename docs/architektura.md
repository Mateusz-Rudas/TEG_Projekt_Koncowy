# Architektura: asystent reklamacji i zwrotów

Stan na 2026-12-01. Opisuje to, co działa dziś, i to, co ma powstać.

## Co robi narzędzie

Klient fikcyjnego sklepu KMS Elektro opisuje problem z zakupem. Asystent dopytuje o fakty, sprawdza zamówienie, liczy terminy i wskazuje, co klientowi przysługuje: odstąpienie od umowy, reklamacja (niezgodność towaru z umową), dobrowolny zwrot według regulaminu, gwarancja producenta, brak podstaw albo przekazanie konsultantowi. Na koniec zapisuje zgłoszenie.

Asystent nie udziela porad prawnych.

## Jak działa dzisiaj (demo)

1. Klient wybiera zamówienie i wpisuje opis.
Od 2026-12-29 czat to sam interfejs: przyjmuje opis i odpowiada, że asystent nie jest podłączony. Poniższy przebieg z przyciskami dotyczy wcześniejszej wersji.

2. Czat zadawał z góry ustalone pytania z przyciskami. Opisu nie analizował.
3. Przeglądarka wysyła odpowiedzi do backendu.
4. Reguły w Pythonie liczą terminy i wybierają wynik.
5. Klient widzi ocenę i przepisy wpisane na sztywno, a potem tworzy zgłoszenie.

Demo **nie używa modelu AI**. Treści prawne nie są zweryfikowane. Terminy nie uwzględniają świąt.

## Jak ma działać docelowo

| Krok | Co się dzieje | Na czym |
|---|---|---|
| 1. Wywiad | klient pisze swobodnie, asystent dopytuje o braki | model, LangGraph |
| 2. Fakty | rozmowa zamienia się w uporządkowany formularz | structured output, Pydantic |
| 3. Zamówienie | agent pobiera datę dostawy i produkt | tool calling, mock sklepu |
| 4. Terminy | liczone bez udziału modelu | kod w Pythonie |
| 5. Klasyfikacja | wybór jednej z sześciu ścieżek | model na podstawie faktów i terminów |
| 6. Źródła | wyszukanie przepisów i punktów regulaminu | RAG: embeddingi i Chroma |
| 7. Odpowiedź | wyjaśnienie z cytowaniami | model |
| 8. Weryfikacja | czy odpowiedź wynika ze źródeł | osobny krok kontrolny |
| 9. Finał | zgłoszenie albo eskalacja | FastAPI |

Jeśli w kroku 8 źródła nie potwierdzają odpowiedzi, sprawa trafia do konsultanta.

## Wariant wieloagentowy

Przyjęty 2026-12-01 po zestawieniu z wytycznymi drugiej osoby z zespołu.

```text
1. Analizator (model): rodzaj problemu i fakty; dopytuje o braki
2. Zamówienie i terminy (narzędzia i kod, bez modelu)
3. Agent procedur (model + RAG): przepisy i regulamin
4. Agent decyzyjny (model): ścieżka i rekomendacja ze źródłami
5. Weryfikacja (osobny krok): czy źródła potwierdzają rekomendację
6. Zgłoszenie albo eskalacja do człowieka
```

- Analizator rozpoznaje tylko rodzaj problemu. Ścieżkę prawną ustala agent decyzyjny, po sprawdzeniu zamówienia i terminów.
- Agent decyzyjny nie liczy dat i nie ocenia sam własnej rekomendacji.
- Najpierw powstaje wariant z jednym agentem jako punkt odniesienia, potem z trzema. Porównujemy trafność, koszt na sprawę i czas odpowiedzi. Trzech agentów zostaje, jeśli ewaluacja pokaże poprawę.

Do uzgodnienia:

- Czy rekomendacja trafia do klienta (dotychczasowe ustalenie: najpierw widok klienta), czy także do pracownika sklepu.
- Do czego służy wartość produktu przy ocenie, np. czy drogie sprawy trafiają do człowieka.
- Baza zamówień: mock w kodzie czy SQLite (propozycja: SQLite).

## Schemat

```text
przeglądarka: sklep (React) z czatem (Streamlit) w ramce
      |  /api, a z czatu HTTP z serwera Streamlit
      v
FastAPI  ---->  mock zamówień, zgłoszenia
      |
      v
agent (LangGraph) ----> model OpenAI
      |            ----> terminy w kodzie
      |            ----> Chroma (przepisy, regulamin)
      v
Langfuse (zapis przebiegu)
```

Agent, model, Chroma i Langfuse to część docelowa. Dziś na miejscu agenta są reguły.

## Stack

| Element | Technologia | Stan |
|---|---|---|
| Strona sklepu | React, TypeScript, Vite | działa |
| Czat | Streamlit (`src/chat`), osadzony w sklepie | działa, bez modelu AI |
| API | Python 3.12, FastAPI, Pydantic | działa |
| Reguły i terminy | Python (`src/ai`) | działa, wymaga weryfikacji prawnej |
| Zamówienia | mock w kodzie | działa |
| Zgłoszenia | pamięć serwera, znikają po restarcie | działa tymczasowo |
| Agent | LangGraph, LangChain | do zrobienia |
| Modele | OpenAI API | do zrobienia |
| Wyszukiwanie | Chroma, embeddingi OpenAI | do zrobienia |
| Ewaluacja i śledzenie | Langfuse | do zrobienia |
| Testy | pytest | tylko backend i hook |
| Jakość | ruff, `pre-commit`, gitleaks | skonfigurowane, `pre-commit` nieuruchomiony |
| CI | GitHub Actions | działa dla backendu |
| Hosting | Cloudflare (`deploy/cloudflare/`) | przygotowany, niewdrożony |

## Gdzie co jest

| Folder | Zawartość |
|---|---|
| `src/ui` | strona sklepu |
| `src/chat` | czat w Streamlit |
| `src/api` | endpointy, mock zamówień, zgłoszenia |
| `src/ai` | reguły i terminy; docelowo agent, prompty, wyszukiwanie |
| `tests` | testy jednostkowe i integracyjne |
| `deploy/cloudflare` | konfiguracja wdrożenia |
| `.claude` | konfiguracja agenta kodującego |

## Wybór modeli (propozycja, niezatwierdzona)

- Start na `gpt-6-luna`, porównanie z `gpt-6.2-sol` w ewaluacji; embeddingi `text-embedding-3-small`.
- Wybór na podstawie trafności, kosztu na sprawę, czasu odpowiedzi i liczby błędów groźnych dla klienta, z progiem ustalonym przed testem.
- Warianty do porównania: wszystko na tańszym modelu, wszystko na droższym, mieszany.
- Ceny i identyfikatory sprawdzono 2026-12-01 w [dokumentacji OpenAI](https://developers.openai.com/api/docs/models); przed użyciem sprawdzić ponownie.
- API jest płatne osobno od subskrypcji ChatGPT.

## Otwarte

- Klucz OpenAI, limit kosztów i płatnik.
- Podział ról i godziny tygodniowo.
- Repozytorium na GitHubie.
- Weryfikacja podstaw prawnych w ISAP i materiałach UOKiK.
