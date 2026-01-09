from django.urls import path
from . import views

app_name = 'admin_panel'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('notificacoes/', views.listar_notificacoes, name='listar_notificacoes'),
    path('notificacoes/criar/', views.criar_notificacao, name='criar_notificacao'),
    path('notificacoes/<int:notificacao_id>/editar/', views.editar_notificacao, name='editar_notificacao'),
    path('notificacoes/<int:notificacao_id>/deletar/', views.deletar_notificacao, name='deletar_notificacao'),
    path('anexos/<int:anexo_id>/deletar/', views.deletar_anexo, name='deletar_anexo'),
    path('importar-alunos/', views.importar_alunos, name='importar_alunos'),
    path('importar-alunos/exemplo.csv', views.download_csv_exemplo, name='download_csv_exemplo'),
]

