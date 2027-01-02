# Asystent AI do reklamacji i zwrotów

Projekt końcowy z Technologii Generatywnych (zespół 2-osobowy, termin 23.01.2027). Asystent dla fikcyjnego sklepu internetowego KMS Elektro prowadzi z klientem rozmowę o zwrocie lub reklamacji, zestawia fakty z regulaminem i prawem konsumenckim i wskazuje, co klientowi przysługuje. Asystent nie udziela porad prawnych; dane sklepu są syntetyczne.

Stan, decyzje i architektura: `docs/decisions.md`, `docs/architektura.md`. Zasady Claude Code poniżej obowiązują obie osoby w zespole.

## Zasady dla agenta

- **Nie wykonuj operacji zmieniających repozytorium:** `git add`, `commit`, `push`, `merge`, `rebase`, `tag`, tworzenie branchy i PR-ów. Commity robi wyłącznie człowiek. Dozwolone jest tylko `git status`, `diff`, `log`, `show`. Hook w `.claude/hooks/git_guard.py` wymusza to technicznie.
- Gdy zespół prosi o przygotowanie zmian do wrzucenia, użyj skilla `commit-prep`: podsumowanie zmian, podział na małe commity, gotowe komendy do skopiowania i opis PR-a. Bez `Co-Authored-By`.
- Nie czytaj i nie wypisuj `.env`. Klucze API tylko w `.env` (wzór w `.env.example`).
- Istotne decyzje o zakresie i technologiach omawiaj z użytkownikiem, zanim je wdrożysz. Przy większej funkcji najpierw plan, potem mała implementacja z testami.
- Treści prawne nie pochodzą z pamięci modelu: źródłem są oficjalne akty i materiały UOKiK, z datą.
- Po każdym etapie zaproponuj wpis do `AGENTS_REPORT.md` zgodny z prawdą; fakty, zwłaszcza o ręcznych poprawkach, uzupełnia zespół.
- Przed pracą sprawdź `git status`, bo drugi członek zespołu też używa Claude Code i zmienia repo.

## Stos

- Backend: Python 3.12, `uv`, FastAPI, Pydantic (`src/api`, `src/ai`).
- Frontend: strona sklepu w React, TypeScript, Vite (`src/ui`); czat w Streamlit (`src/chat`), osadzony w sklepie pod `/chat`.
- Planowane (jeszcze nie zainstalowane): LangChain i LangGraph, modele OpenAI, Chroma, Langfuse.

## Komendy

Wymagane: `uv` i Node.js.

```bash
uv sync                                    # zależności Pythona
uv run uvicorn api.main:app --reload       # backend, port 8000
uv run streamlit run src/chat/app.py       # czat, port 8501
npm --prefix src/ui install                # zależności frontendu
npm --prefix src/ui run dev                # frontend, port 5173 (proxy /api do 8000)
```

Testy i jakość:

```bash
uv run pytest                              # testy jednostkowe i integracyjne, bez sieci
uv run ruff check .                        # lint
uv run ruff format .                       # formatowanie
npm --prefix src/ui run build              # sprawdzenie typów i build frontendu
uv run pre-commit install                  # raz po sklonowaniu repo
```

Hosting demo: `deploy/cloudflare/` (opis w `README.md`). Frontend nie ma jeszcze testów.

## Struktura

- `src/ai`: logika sprawy; dziś reguły i terminy, docelowo agent, prompty i wyszukiwanie.
- `src/api`: endpointy, mock sklepu (`mock_shop.py`), zgłoszenia w pamięci (`tickets.py`).
- `src/ui`: strona sklepu, panel konta.
- `src/chat`: czat w Streamlit; rozmawia z API przez HTTP, układ z `streamlit/demo-ai-assistant`; wygląd sklepu dopasowany do domyślnego motywu Streamlit.
- `data/corpus` (przepisy), `data/policy` (regulamin, zasady zwrotów, FAQ): korpus dla RAG; źródła w `docs/zrodla.md`.
- `tests/unit`, `tests/integration`: pytest.
- `docs`: architektura i decyzje. `.claude`: konfiguracja agenta.

Podział pracy: osoba A odpowiada za część AI (`src/ai`, korpus, RAG, ewaluacja), osoba B za aplikację i DevOps (`src/api`, `src/ui`, CI, dane sklepu). Obie osoby muszą umieć wyjaśnić całość.

## Konwencje

- Identyfikatory w kodzie po angielsku; komentarze, teksty interfejsu i dokumentacja po polsku.
- Terminy liczy kod (`src/ai/terms.py`), nigdy model.
- Testy jednostkowe bez wywołań modelu ani sieci; LLM w testach mockujemy.
- Branche: `feat/`, `fix/`, `docs/`, `test/`, `chore/`. Commity w formacie Conventional Commits. PR przegląda druga osoba.
- Zgłoszenia i zamówienia w demie są w pamięci lub w kodzie i znikają po restarcie.

## Uwagi

- Hook `git_guard.py` wymaga `python3` w `PATH`; bez niego blokada git nie działa.
- Demo działa bez modelu AI: czat to sam interfejs z pustym panelem sprawy, a agenta podłącza się w `get_response` (`src/chat/app.py`). Przepisy w `src/ai` są wpisane na sztywno i niezweryfikowane.
