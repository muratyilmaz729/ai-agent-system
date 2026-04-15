from agents.tools.base import BaseTool
from agents.tools.calculator import CalculatorTool
from agents.tools.weather import WeatherTool
from agents.tools.note_manager import NoteManagerTool


class ToolRegistry:
    """
    Tüm tool'ları kayıt altında tutan merkezi sistem.
    
    Agent burada kayıtlı tool'ları bilir ve gerektiğinde çağırır.
    Yeni bir tool eklemek istediğinde sadece buraya register etmen yeterli.
    """

    def __init__(self):
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool):
        """Yeni bir tool kaydet"""
        self._tools[tool.name] = tool

    def get_tool(self, name: str) -> BaseTool | None:
        """İsme göre tool getir"""
        return self._tools.get(name)

    def get_all_tools(self) -> list[BaseTool]:
        """Tüm kayıtlı tool'ları getir"""
        return list(self._tools.values())

    def get_gemini_tools(self) -> list[dict]:
        """Tüm tool'ları Gemini formatında getir"""
        return [tool.to_gemini_tool() for tool in self._tools.values()]

    def get_tool_names(self) -> list[str]:
        """Kayıtlı tool isimlerini getir"""
        return list(self._tools.keys())


def create_default_registry() -> ToolRegistry:
    """
    Varsayılan tool'larla bir registry oluştur.
    Yeni tool eklediğinde buraya da ekle!
    """
    registry = ToolRegistry()
    registry.register(CalculatorTool())
    registry.register(WeatherTool())
    registry.register(NoteManagerTool())
    return registry
