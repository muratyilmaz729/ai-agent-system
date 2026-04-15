from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render

def chat_page(request):
    return render(request, 'chat.html')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('agents.urls')),
    path('', chat_page, name='chat-page'),
]
