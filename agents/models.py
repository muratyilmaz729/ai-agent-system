from django.db import models
import uuid


class Conversation(models.Model):
    """
    Bir konuşma oturumu.
    Agent Memory'nin temel birimi: Agent hangi konuşmada olduğunu bilir
    ve o konuşmadaki tüm mesajları hatırlayabilir.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255, default="Yeni Konuşma")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.title} ({self.id})"


class Message(models.Model):
    """
    Konuşmadaki tek bir mesaj.
    Role alanı, mesajın kimden geldiğini belirtir:
    - user: Kullanıcıdan gelen mesaj
    - assistant: Agent'ın cevabı
    - tool_call: Agent'ın bir tool çağırma isteği
    - tool_result: Tool'un döndürdüğü sonuç
    """
    ROLE_CHOICES = [
        ('user', 'Kullanıcı'),
        ('assistant', 'Asistan'),
        ('tool_call', 'Tool Çağrısı'),
        ('tool_result', 'Tool Sonucu'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(
        Conversation, 
        on_delete=models.CASCADE, 
        related_name='messages'
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()
    tool_name = models.CharField(max_length=100, blank=True, null=True)  # Hangi tool çağrıldı
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.role}] {self.content[:50]}"
