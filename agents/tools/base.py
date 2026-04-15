from abc import ABC, abstractmethod


class BaseTool(ABC):
    """
    Tüm tool'ların miras alacağı temel sınıf.
    
    Her tool'un 3 şeyi olmalı:
    1. name: Tool'un adı (LLM bu isimle çağırır)
    2. description: Ne işe yaradığı (LLM buna bakarak karar verir)
    3. parameters: Hangi parametreleri aldığı
    4. execute(): Asıl işi yapan fonksiyon
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Tool'un benzersiz adı"""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Tool'un ne yaptığının açıklaması - LLM bunu okuyarak tool'u kullanıp kullanmamaya karar verir"""
        pass

    @property
    @abstractmethod
    def parameters(self) -> dict:
        """
        Tool'un kabul ettiği parametreler.
        Google Gemini'nin function calling formatında olmalı.
        """
        pass

    @abstractmethod
    def execute(self, **kwargs) -> str:
        """
        Tool'u çalıştır ve sonucu string olarak döndür.
        Agent bu sonucu okuyup kullanıcıya cevap oluşturur.
        """
        pass

    def to_gemini_tool(self) -> dict:
        """
        Tool'u Gemini API'nin anlayacağı formata çevir.
        Bu format sayesinde Gemini, tool'u ne zaman çağıracağını bilir.
        """
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
        }
