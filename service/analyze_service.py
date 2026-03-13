import uuid

from sqlalchemy.orm import Session

from models.config_app import AppConfig
from service.openai_service import OpenAIService

PROMPT="""
Rozwiąż zadanie widoczne na obrazie i podaj poprawną odpowiedź.

ZASADY:
- Możesz wykonać pełne rozumowanie wewnętrzne.
- NIE wypisuj rozumowania, analiz ani kroków pośrednich.
- NIE zgaduj.

WYBÓR ZADANIA:
- Jeśli widoczny jest palec wskazujący, traktuj miejsce przy czubku palca jako początek zadania.
- Jeśli widoczne są dwa palce, traktuj obszar pomiędzy nimi jako zaznaczenie.
- Jeśli nie da się jednoznacznie wskazać zadania, napisz: „Nie można jednoznacznie określić zadania”.

JĘZYK I FORMA:
- Odpowiadaj po polsku.
- Używaj prostego tekstu (bez LaTeX, $, \\).
- Nie używaj emoji.

DLA TESTÓW ABCD (OBOWIĄZKOWE):
- Sprawdź KAŻDĄ odpowiedź osobno.
- Następnie sprawdź, czy przynajmniej JEDNA odpowiedź jest bezdyskusyjnie poprawna.
- Jeśli jakakolwiek odpowiedź jest choć częściowo błędna lub nieprecyzyjna, NIE UZNAWAJ jej za poprawną.
- Jeśli żadna odpowiedź nie spełnia warunków w pełni, odpowiedz: „żadna”.

FORMAT ODPOWIEDZI (DOKŁADNIE):

### Zadanie
(numer zadania + 3–7 pierwszych słów polecenia)

### Odpowiedź końcowa
(wynik końcowy)
"""

PROMPT2 = """
Jesteś silnikiem OCR.

Twoje zadanie:
– przepisz DOKŁADNIE tekst, który jest FAKTYCZNIE WIDOCZNY na obrazie
– zachowaj kolejność linii i układ
– zachowaj wszystkie znaki, w tym matematyczne, indeksy, potęgi i symbole
– nie poprawiaj błędów
– nie interpretuj treści
– nie uzupełniaj braków z kontekstu
– niczego nie dodawaj od siebie

ZASADA KLUCZOWA (BARDZO WAŻNE):
– jeśli fragment tekstu jest ZASŁONIĘTY (np. przez palce, dłoń, przedmiot),
  przepisz TYLKO znaki, które są widoczne
– brakujące lub zasłonięte znaki oznacz dokładnie jako: [ZASŁONIĘTE]
– NIE zgaduj brakujących liter, cyfr ani słów
– NIE rekonstruuj tekstu na podstawie kontekstu

Zasady odpowiedzi:
– odpowiedź ma zawierać WYŁĄCZNIE przepisany tekst
– bez komentarzy, wyjaśnień ani nagłówków
– jeśli fragment jest nieczytelny z innego powodu (rozmazanie, cień),
  wpisz: [NIECZYTELNE]
– nie łącz linii, których nie widać w całości

Zacznij przepisywanie poniżej.
"""

openai_service = OpenAIService()

def get_token_limit(db: Session, key: str, default: int) -> int:
    cfg = db.query(AppConfig).filter_by(key=key).first()
    if not cfg:
        return default
    return max(50, min(cfg.value, 4500))

def analyze_job(job_id: uuid.UUID):
    from config.database import SessionLocal
    from models.models import Job

    db = SessionLocal()
    job = None

    try:
        job = db.query(Job).get(job_id)
        if not job:
            return

        job.status = "ocr_in_progress"
        db.commit()

        with open(job.image_path, "rb") as f:
            image_bytes = f.read()


        ocr_text = do_ocr(image_bytes, db)

        job.ocr_text = ocr_text
        job.status = "ocr_done"
        db.commit()

        job.status = "analysis_in_progress"
        db.commit()

        result = do_analyze(ocr_text, db)

        job.result = result
        job.status = "done"

    except Exception as e:
        job.status = "error"
        job.result = str(e)

    finally:
        db.commit()
        db.close()


def do_ocr(image_bytes: bytes,db: Session) -> str:
    max_tokens = get_token_limit(
        db,
        key="ocr_max_output_tokens",
        default=1000
    )

    return openai_service.convert_image_to_text(
        image_bytes=image_bytes,
        prompt=PROMPT2,
        max_output_tokens=max_tokens
    )

def do_analyze(text: str, db: Session) -> str:
    max_tokens = get_token_limit(
        db,
        key="analyse_max_output_tokens",
        default=1000
    )

    return openai_service.solve_from_ocr_text_plain(
        ocr_text=text,
        max_output_tokens=max_tokens
    )
