# Kontrakt: agent i aplikacja

Opisuje, co wchodzi do części AI i co z niej wychodzi. Schematy są w `src/ai/schemas.py`, a przykłady poniżej sprawdza test `tests/unit/test_schemas.py`, więc opis i kod nie mogą się rozjechać.

Status: propozycja do potwierdzenia przez drugą osobę z zespołu. Po zmergowaniu zmieniamy kontrakt tylko wspólnym PR-em.

## Endpoint

`POST /chat`: wejście `ChatRequest`, wyjście `ChatResponse`. Jedna wiadomość klienta daje jedną odpowiedź agenta. Historię rozmowy trzyma serwer, pod kluczem `session_id`.

## Wejście: `ChatRequest`

| Pole | Typ | Ograniczenia | Opis |
|---|---|---|---|
| `session_id` | tekst | 1-64 znaki | identyfikator rozmowy, generuje go frontend (uuid) |
| `message` | tekst | 1-1000 znaków | wiadomość klienta |
| `order_id` | tekst lub brak | | numer zamówienia wybrany w interfejsie; gdy go brak, agent szuka zamówienia sam |

## Wyjście: `ChatResponse`

| Pole | Typ | Opis |
|---|---|---|
| `session_id` | tekst | ten sam, co w wejściu |
| `reply` | tekst | odpowiedź do wyświetlenia klientowi |
| `state` | `asking`, `answered`, `escalated` | agent dopytuje, odpowiedział, albo przekazał sprawę człowiekowi |
| `missing_facts` | lista tekstów | czego agent jeszcze potrzebuje (przy `asking`) |
| `assessment` | `Assessment` lub brak | ocena sprawy: ścieżka, tytuł, wyjaśnienie, termin, flaga eskalacji (struktura z `ai.rules`) |
| `sources` | lista `Source` | źródła odpowiedzi |

`Source`: `title`, `fragment`, `url` (może być brak), `retrieved` (data pobrania, może być brak).

## Błędy

| Kod | Kiedy |
|---|---|
| 404 | nie ma zamówienia o podanym `order_id` |
| 422 | niepoprawne wejście (pusta lub zbyt długa wiadomość, brak `session_id`) |
| 503 | błąd modelu lub niedostępny agent |

Treść błędu: `{"detail": "opis po polsku"}` (standard FastAPI).

## Przykłady

Wejście:

```json
{
  "session_id": "5f0c2d1e-8a41-4a57-b0d5-3c2f6b9e7a10",
  "message": "Laptop z zamówienia KMS-1002 wyłącza się po kilku minutach.",
  "order_id": "KMS-1002"
}
```

Agent dopytuje (`asking`):

```json
{
  "session_id": "5f0c2d1e-8a41-4a57-b0d5-3c2f6b9e7a10",
  "reply": "Rozumiem. Czy laptop był używany w sposób zgodny z przeznaczeniem i czy nie został zalany lub uszkodzony?",
  "state": "asking",
  "missing_facts": ["user_damage"],
  "assessment": null,
  "sources": []
}
```

Agent odpowiada ze źródłami (`answered`):

```json
{
  "session_id": "5f0c2d1e-8a41-4a57-b0d5-3c2f6b9e7a10",
  "reply": "Możesz złożyć reklamację z tytułu niezgodności towaru z umową. W pierwszej kolejności przysługuje naprawa albo wymiana.",
  "state": "answered",
  "missing_facts": [],
  "assessment": {
    "outcome": "non_conformity",
    "title": "Reklamacja: niezgodność towaru z umową",
    "explanation": "Możesz złożyć reklamację. W pierwszej kolejności przysługuje naprawa albo wymiana towaru.",
    "deadline": "2027-04-20",
    "sources": ["Ustawa o prawach konsumenta, art. 43c"],
    "escalate": false
  },
  "sources": [
    {
      "title": "Ustawa o prawach konsumenta, art. 43c",
      "fragment": "Fragment przepisu pobrany z korpusu.",
      "url": null,
      "retrieved": "2026-12-20"
    }
  ]
}
```

Agent przekazuje sprawę człowiekowi (`escalated`):

```json
{
  "session_id": "5f0c2d1e-8a41-4a57-b0d5-3c2f6b9e7a10",
  "reply": "Nie potrafię jednoznacznie zakwalifikować tej sprawy, więc przekazuję ją konsultantowi.",
  "state": "escalated",
  "missing_facts": [],
  "assessment": {
    "outcome": "unclear",
    "title": "Sprawa wymaga konsultanta",
    "explanation": "Nie potrafię jednoznacznie zakwalifikować tego zgłoszenia.",
    "deadline": null,
    "sources": [],
    "escalate": true
  },
  "sources": []
}
```

## Do potwierdzenia

1. `session_id` generuje frontend, a historię trzyma serwer.
2. `order_id` jest opcjonalny; bez niego agent szuka zamówienia narzędziem.
3. Źródło to obiekt z tytułem, fragmentem, linkiem i datą pobrania, więc korpus musi mieć te metadane.
4. Zgłoszenie po rozmowie powstaje z `session_id` (serwer zna fakty z rozmowy), a nie z formularza wysłanego z interfejsu.

## Zasady zmian

- Pole można dodać tylko z wartością domyślną, żeby nie psuć drugiej strony.
- Usunięcie lub zmiana typu pola wymaga wspólnego PR-a i aktualizacji tego pliku oraz testów.
