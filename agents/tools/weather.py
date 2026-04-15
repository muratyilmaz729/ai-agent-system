import random
from .base import BaseTool


class WeatherTool(BaseTool):
    """
    Hava durumu bilgisi veren tool (simüle edilmiş).
    
    Gerçek projede bir hava durumu API'sine bağlanırdı.
    Burada rastgele veri üretiyoruz - önemli olan Agent'ın
    tool'u NASIL çağırdığı ve sonucu NASIL kullandığı.
    """

    @property
    def name(self) -> str:
        return "weather"

    @property
    def description(self) -> str:
        return "Belirtilen şehrin güncel hava durumu bilgisini getirir."

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "Hava durumu sorgulanacak şehir adı. Örnek: 'İstanbul'"
                }
            },
            "required": ["city"]
        }

    def execute(self, city: str) -> str:
        # Simüle edilmiş hava durumu verisi
        weather_conditions = ["Güneşli", "Parçalı Bulutlu", "Yağmurlu", "Karlı", "Sisli", "Açık"]
        condition = random.choice(weather_conditions)
        temp = random.randint(-5, 40)
        humidity = random.randint(30, 90)

        return (
            f"{city} Hava Durumu:\n"
            f"  Durum: {condition}\n"
            f"  Sıcaklık: {temp}°C\n"
            f"  Nem: %{humidity}"
        )
