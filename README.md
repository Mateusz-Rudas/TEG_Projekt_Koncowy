# Asystent AI do reklamacji i zwrotów

Projekt końcowy z Technologii Generatywnych (TEG).

Asystent dla fikcyjnego internetowego sklepu z elektroniką. Prowadzi z klientem rozmowę, zbiera fakty o zakupie i problemie, zestawia je z regulaminem sklepu i polskim prawem konsumenckim i wskazuje, jaka ścieżka przysługuje klientowi, podając źródła.

> Asystent nie udziela porad prawnych. Sklep, zamówienia i regulamin są fikcyjne.

## Stan

Wersja demonstracyjna (lokalna): strona fikcyjnego sklepu KMS Elektro z panelem konta i zakładką zwrotów. **Nie ma tu jeszcze modelu AI ani RAG**: czat to sam interfejs z pustymi polami na elementy asystenta i nie ocenia jeszcze spraw. Reguły oceny są w `src/ai/rules.py`, niezweryfikowane. Zgłoszenia znikają po restarcie backendu.

## Uruchomienie

Wymagane: [uv](https://docs.astral.sh/uv/) (pobierze właściwego Pythona).

```bash
uv sync
```

```bash
uv run uvicorn api.main:app --reload
```

Backend odpowiada pod `http://127.0.0.1:8000/health`.

Czat z asystentem (Streamlit), w drugim terminalu:

```bash
uv run streamlit run src/chat/app.py
```

Strona sklepu (wymaga Node.js), w trzecim terminalu:

```bash
npm --prefix src/ui install
```

```bash
npm --prefix src/ui run dev
```

Sklep jest pod `http://localhost:5173`. Czat jest osadzony w zakładce „Nowe zgłoszenie” i wymaga wszystkich trzech procesów.

Po sklonowaniu repozytorium włącz sprawdzanie przed commitem:

```bash
uv run pre-commit install
```

## Planowany stos

| Warstwa | Technologia |
|---|---|
| Backend | Python 3.12, uv, FastAPI, Pydantic |
| AI | LangChain, LangGraph, modele OpenAI |
| Wyszukiwanie | Chroma |
| Strona sklepu | React, Vite, TypeScript |
| Czat | Streamlit |
| Tracing i ewaluacja | Langfuse |

## Wdrożenie demo na Cloudflare

Konfiguracja w `deploy/cloudflare/`: jeden Worker serwuje stronę i FastAPI pod `/api`. Zgłoszenia są w pamięci i mogą znikać. Czat w Streamlit tam nie działa, a konfiguracji `deploy/` nie ma jeszcze w repo.

```bash
sh deploy/cloudflare/build.sh
```

Pozostałe komendy uruchamiaj w `deploy/cloudflare/`: `npm install`, `uv sync`, `npx wrangler login`, a potem `uv run pywrangler deploy`.

## Testy

```bash
uv run pytest
```

## Praca z Claude Code

Konfiguracja w `.claude/`:

- `settings.json`: reguły odmowy dla operacji git i odczytu `.env`,
- `hooks/git_guard.py`: z gita przepuszcza tylko `status`, `diff`, `log`, `show`; blokuje `gh`,
- `skills/commit-prep`: przygotowuje komendy do commitu bez ich uruchamiania.

Hook chroni przed pomyłką, nie przed celowym obejściem (np. komenda w zmiennej, skrypcie lub kodzie Pythona). Wymaga `python3` w `PATH`.

## Dokumentacja

- [Zasady pracy z Claude Code](CLAUDE.md)
- [Architektura](docs/architektura.md)
- [Decyzje projektowe](docs/decisions.md)
- [Raport z użycia agentów AI](AGENTS_REPORT.md)
