---
name: commit-prep
description: Przygotowuje komendy git i opis PR-a do ręcznego wykonania przez zespół. Używaj, gdy użytkownik chce wrzucić zmiany na GitHub, prosi o komendy do commitu albo o opis zmian.
---

# Przygotowanie commitu

Niczego nie zmieniasz w repozytorium. Z gita wolno użyć tylko `status`, `diff`, `log` i `show`. Komendy zmieniające stan podajesz jako tekst do skopiowania.

## Kroki

1. Uruchom `git status` i `git diff --stat`, przeczytaj diff oraz nowe pliki.
2. Sprawdź, czy w zmianach nie ma sekretów, plików `.env`, dużych plików ani prywatnych danych. Jeśli są, zgłoś to przed podaniem komend.
3. Uruchom testy dostępne w projekcie i powiedz, jaki był wynik. Nie ukrywaj błędów.
4. Pokaż krótkie podsumowanie zmian i zaproponuj podział na małe, logiczne commity.
5. Podaj:
   - nazwę brancha (`feat/`, `fix/`, `docs/`, `test/`, `chore/`),
   - dla każdego commitu `git add` z konkretnymi plikami (nigdy `git add .`) i `git commit` z komunikatem w formacie Conventional Commits,
   - `git push`,
   - tytuł i opis PR-a: co się zmieniło, dlaczego, jak sprawdzono.
6. Zaproponuj wpis do `AGENTS_REPORT.md`, jeśli etap go jeszcze nie ma.

## Zasady

- Każda komenda w osobnym bloku kodu `bash`.
- Bez trailera `Co-Authored-By` i innych dopisków o autorstwie agenta.
- Przy pustym repozytorium (brak commitów) pierwszy commit trafia bezpośrednio na `main`; branche i PR-y zaczynają się po nim.
