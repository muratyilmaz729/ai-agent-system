from .base import BaseTool


class CalculatorTool(BaseTool):
    """
    Matematiksel işlemler yapan tool.
    
    Agent, kullanıcı bir hesaplama sorduğunda bu tool'u çağırır.
    Örnek: "145 * 37 kaç eder?" → Agent calculator tool'unu çağırır
    """

    @property
    def name(self) -> str:
        return "calculator"

    @property
    def description(self) -> str:
        return "Matematiksel ifadeleri hesaplar. Toplama, çıkarma, çarpma, bölme ve daha karmaşık işlemler yapabilir."

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Hesaplanacak matematiksel ifade. Örnek: '(145 * 37) + 100'"
                }
            },
            "required": ["expression"]
        }

    def execute(self, expression: str) -> str:
        try:
            # GÜVENLİK NOTU: Gerçek projede eval() kullanılmamalı!
            # Burada öğrenme amaçlı basit tutuyoruz.
            # Üretimde 'numexpr' veya 'sympy' gibi güvenli kütüphaneler kullanılır.
            allowed_chars = set('0123456789+-*/.() ')
            if not all(c in allowed_chars for c in expression):
                return "Hata: Sadece matematiksel ifadeler kabul edilir."
            
            result = eval(expression)
            return f"Hesaplama sonucu: {expression} = {result}"
        except Exception as e:
            return f"Hesaplama hatası: {str(e)}"
