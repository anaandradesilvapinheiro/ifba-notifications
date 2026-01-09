from django.urls import path
from . import views

app_name = 'student_portal'

urlpatterns = [
    path('', views.home, name='home'),
    path('notificacao/<int:notificacao_id>/', views.notificacao_detalhes, name='notificacao_detalhes'),
    path('grupos/', views.meus_grupos, name='meus_grupos'),
    path('grupos/<int:grupo_id>/inscrever/', views.inscrever_grupo, name='inscrever_grupo'),
    path('grupos/<int:grupo_id>/desinscrever/', views.desinscrever_grupo, name='desinscrever_grupo'),
]

