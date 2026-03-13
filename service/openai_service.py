import base64

from openai import OpenAI
from sqlalchemy.orm import Session

from models.config_app import AppConfig


def get_token_limit(db: Session, key: str, default: int) -> int:
    cfg = db.query(AppConfig).filter_by(key=key).first()
    return cfg.value if cfg else default

class OpenAIService:
    def __init__(
            self,
            model: str = "gpt-5.2",
    ):
        self.client = OpenAI()
        self.model = model

    def analyze_image(
            self,
            image_bytes: bytes,
            prompt: str,
            max_output_tokens: int = 800
    ) -> str:
        image_base64 = base64.b64encode(image_bytes).decode("utf-8")

        response = self.client.responses.create(
            model=self.model,
            max_output_tokens=max_output_tokens,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": prompt,
                        },
                        {
                            "type": "input_image",
                                "image_url": f"data:image/jpeg;base64,{image_base64}"
                        },
                    ],
                }
            ],
        )

        return response.output_text

    def convert_image_to_text(
            self,
            image_bytes: bytes,
            prompt: str,
            max_output_tokens: int = 1000
    ) -> str:
        image_base64 = base64.b64encode(image_bytes).decode("utf-8")

        response = self.client.responses.create(
            model=self.model,
            max_output_tokens=max_output_tokens,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": prompt,
                        },
                        {
                            "type": "input_image",
                            "image_url": f"data:image/jpeg;base64,{image_base64}"
                        }
                    ]
                }
            ]
        )

        return response.output_text

    def solve_from_ocr_text_plain(self,
                                  ocr_text: str,
                                  max_output_tokens: int = 1000
                                  ) -> str:
        prompt = f"""
            Masz tekst zadania pochodzący z OCR.
            
            ZASADY (BEZWZGLĘDNE):
            - Opieraj się WYŁĄCZNIE na podanym tekście.
            - NIE zgaduj faktów, ale rozwiązuj zadanie, jeśli jest to możliwe.
            - Jeśli zadanie zawiera listę odpowiedzi oznaczonych (a), b), c)...),
              a nie podano, ile odpowiedzi jest poprawnych,
              przyjmij, że poprawnych odpowiedzi może być WIELE.
            - Jeśli żadna odpowiedź nie jest poprawna, napisz: ŻADNA.
            - Napisz: NIE MOŻNA JEDNOZNACZNIE ROZWIĄZAĆ TYLKO wtedy,
              gdy brakuje kluczowej treści lub dane są sprzeczne.
            
            FORMAT ODPOWIEDZI
            - Używaj WYŁĄCZNIE czystego tekstu.
            - NIE używaj LaTeX-a ani żadnych wzorów matematycznych.
            - Jeśli występują symbole matematyczne, zapisuj je tekstowo:
              <=  >=  !=  ->  |  ∩  ∪
            - Każdy krok w osobnej linii.
            - Odpowiedzi oznaczaj dokładnie:
              a), b), c), ...
            
            TEKST Z OCR:
            \"\"\"
            {ocr_text}
            \"\"\"
            """

        response = self.client.responses.create(
            model=self.model,
            max_output_tokens=max_output_tokens,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": prompt
                        }
                    ]
                }
            ]
        )

        return response.output_text.strip()