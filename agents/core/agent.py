from google import genai
from google.genai import types
from django.conf import settings

from .tool_registry import ToolRegistry, create_default_registry
from .prompts import RESEARCH_ASSISTANT_PROMPT


class ResearchAgent:
    """
    Araştırma Asistanı Agent'ı.
    
    Bu sınıf, Agent Loop'u implement eder:
    1. Kullanıcı mesajını al
    2. LLM'e tool tanımlarıyla birlikte gönder
    3. LLM tool çağırmak istiyorsa → tool'u çalıştır, sonucu LLM'e geri gönder
    4. LLM text cevap veriyorsa → kullanıcıya döndür
    5. Adım 3-4'ü LLM final cevap verene kadar tekrarla
    """

    MAX_TOOL_CALLS = 5  # Sonsuz döngüyü engelle

    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.tool_registry: ToolRegistry = create_default_registry()

    def _build_gemini_tools(self) -> list[types.Tool]:
        """Tool tanımlarını Gemini SDK formatında oluştur"""
        function_declarations = []
        for tool in self.tool_registry.get_all_tools():
            function_declarations.append(
                types.FunctionDeclaration(
                    name=tool.name,
                    description=tool.description,
                    parameters=tool.parameters,
                )
            )
        return [types.Tool(function_declarations=function_declarations)]

    def _build_message_history(self, messages: list[dict]) -> list[types.Content]:
        """
        Veritabanındaki mesaj geçmişini Gemini formatına çevir.
        Bu, Agent'ın 'hafızasıdır' — önceki mesajları hatırlar.
        """
        history = []
        for msg in messages:
            if msg['role'] == 'user':
                history.append(
                    types.Content(
                        role="user",
                        parts=[types.Part.from_text(text=msg['content'])]
                    )
                )
            elif msg['role'] == 'assistant':
                history.append(
                    types.Content(
                        role="model",
                        parts=[types.Part.from_text(text=msg['content'])]
                    )
                )
        return history

    def run(self, user_message: str, conversation_history: list[dict]) -> dict:
        """
        🔄 AGENT LOOP — Bu fonksiyon agent'ın ana döngüsüdür.
        
        Args:
            user_message: Kullanıcının yeni mesajı
            conversation_history: Önceki mesajlar (hafıza)
            
        Returns:
            {
                "response": str,          # Agent'ın final cevabı
                "tool_calls": list[dict],  # Kullanılan tool'lar ve sonuçları
            }
        """
        # 1. Mesaj geçmişini hazırla
        history = self._build_message_history(conversation_history)

        # Yeni kullanıcı mesajını ekle
        history.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_message)]
            )
        )

        # Tool tanımlarını hazırla
        gemini_tools = self._build_gemini_tools()

        tool_calls_log = []  # Hangi tool'lar çağrıldı kayıt
        iteration = 0

        # 🔄 AGENT LOOP BAŞLANGICI
        while iteration < self.MAX_TOOL_CALLS:
            iteration += 1

            # 2. LLM'e gönder (tool tanımlarıyla birlikte)
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=history,
                config=types.GenerateContentConfig(
                    system_instruction=RESEARCH_ASSISTANT_PROMPT,
                    tools=gemini_tools,
                    temperature=0.7,
                ),
            )

            # 3. Cevabı kontrol et
            candidate = response.candidates[0]
            parts = candidate.content.parts

            # Function call var mı kontrol et
            function_calls = [p for p in parts if p.function_call]

            if not function_calls:
                # ✅ Tool çağrısı yok → Final cevap!
                final_text = ""
                for part in parts:
                    if part.text:
                        final_text += part.text
                
                return {
                    "response": final_text,
                    "tool_calls": tool_calls_log,
                }

            # 4. Tool çağrıları var → Her birini çalıştır
            # Önce model'in cevabını history'ye ekle
            history.append(candidate.content)

            function_response_parts = []
            for fc_part in function_calls:
                fc = fc_part.function_call
                tool_name = fc.name
                tool_args = dict(fc.args) if fc.args else {}

                print(f"  🔧 Tool çağrılıyor: {tool_name}({tool_args})")

                # Tool'u bul ve çalıştır
                tool = self.tool_registry.get_tool(tool_name)
                if tool:
                    result = tool.execute(**tool_args)
                else:
                    result = f"Hata: '{tool_name}' adında bir tool bulunamadı."

                print(f"  📋 Tool sonucu: {result}")

                tool_calls_log.append({
                    "tool": tool_name,
                    "args": tool_args,
                    "result": result,
                })

                # 5. Tool sonucunu Gemini'ye geri gönder
                function_response_parts.append(
                    types.Part.from_function_response(
                        name=tool_name,
                        response={"result": result}
                    )
                )

            # Tool sonuçlarını history'ye ekle
            history.append(
                types.Content(
                    role="user",
                    parts=function_response_parts
                )
            )

            # 🔄 Döngü devam eder — LLM sonuçları değerlendirecek

        # Maksimum iterasyona ulaşıldı
        return {
            "response": "Üzgünüm, çok fazla adım gerekti. Lütfen sorunuzu daha basit bir şekilde sorun.",
            "tool_calls": tool_calls_log,
        }
