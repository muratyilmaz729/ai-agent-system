from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Conversation, Message
from .serializers import ConversationSerializer, ChatInputSerializer
from .core.agent import ResearchAgent


class ChatView(APIView):
    """
    Ana chat endpoint'i.
    POST /api/chat/ → Agent'a mesaj gönder
    """

    def post(self, request):
        serializer = ChatInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_message = serializer.validated_data['message']
        conversation_id = serializer.validated_data.get('conversation_id')

        # Conversation al veya oluştur
        if conversation_id:
            try:
                conversation = Conversation.objects.get(id=conversation_id)
            except Conversation.DoesNotExist:
                return Response(
                    {"error": "Konuşma bulunamadı"}, 
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            conversation = Conversation.objects.create(title=user_message[:50])

        # Kullanıcı mesajını kaydet
        Message.objects.create(
            conversation=conversation,
            role='user',
            content=user_message,
        )

        # Konuşma geçmişini al (hafıza)
        history = list(
            conversation.messages.filter(
                role__in=['user', 'assistant']
            ).values('role', 'content')
        )
        # Son eklenen user mesajını çıkar (zaten agent.run'a gönderiyoruz)
        history = history[:-1]

        # 🤖 Agent'ı çalıştır!
        agent = ResearchAgent()
        result = agent.run(
            user_message=user_message,
            conversation_history=history,
        )

        # Agent cevabını kaydet
        Message.objects.create(
            conversation=conversation,
            role='assistant',
            content=result['response'],
        )

        # Tool çağrılarını da kaydet (öğrenme amaçlı görmek için)
        for tc in result['tool_calls']:
            Message.objects.create(
                conversation=conversation,
                role='tool_call',
                content=f"Tool: {tc['tool']} | Args: {tc['args']} | Result: {tc['result']}",
                tool_name=tc['tool'],
            )

        return Response({
            "conversation_id": str(conversation.id),
            "response": result['response'],
            "tool_calls": result['tool_calls'],
        })


class ConversationListView(APIView):
    """Tüm konuşmaları listele"""

    def get(self, request):
        conversations = Conversation.objects.all()[:20]
        serializer = ConversationSerializer(conversations, many=True)
        return Response(serializer.data)


class ConversationDetailView(APIView):
    """Tek bir konuşmanın detayı (tüm mesajlarla)"""

    def get(self, request, conversation_id):
        try:
            conversation = Conversation.objects.get(id=conversation_id)
        except Conversation.DoesNotExist:
            return Response(
                {"error": "Konuşma bulunamadı"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = ConversationSerializer(conversation)
        return Response(serializer.data)
