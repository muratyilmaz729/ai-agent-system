from .base import BaseTool

# Basit in-memory not deposu (öğrenme amaçlı)
_notes_store: dict[str, str] = {}


class NoteManagerTool(BaseTool):
    """
    Not ekleme ve listeleme tool'u.
    
    Bu tool, Agent'ın 'state' (durum) yönetimini gösterir.
    Agent bir bilgiyi kaydedip sonra hatırlayabilir.
    """

    @property
    def name(self) -> str:
        return "note_manager"

    @property
    def description(self) -> str:
        return (
            "Not defteri yönetimi. Not ekleyebilir veya mevcut notları listeleyebilir. "
            "Kullanıcı bir şeyi hatırlamanı istediğinde veya not almasını söylediğinde bu tool'u kullan."
        )

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["add", "list"],
                    "description": "Yapılacak işlem: 'add' (not ekle) veya 'list' (notları listele)"
                },
                "title": {
                    "type": "string",
                    "description": "Notun başlığı (sadece 'add' işleminde gerekli)"
                },
                "content": {
                    "type": "string",
                    "description": "Notun içeriği (sadece 'add' işleminde gerekli)"
                }
            },
            "required": ["action"]
        }

    def execute(self, action: str, title: str = "", content: str = "") -> str:
        if action == "add":
            if not title or not content:
                return "Hata: Not eklemek için 'title' ve 'content' gerekli."
            _notes_store[title] = content
            return f"✅ Not kaydedildi: '{title}'"

        elif action == "list":
            if not _notes_store:
                return "📝 Henüz hiç not yok."
            notes_text = "📝 Kayıtlı Notlar:\n"
            for i, (t, c) in enumerate(_notes_store.items(), 1):
                notes_text += f"  {i}. {t}: {c}\n"
            return notes_text

        else:
            return f"Hata: Bilinmeyen işlem '{action}'. 'add' veya 'list' kullanın."
