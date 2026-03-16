from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('simulate/', views.simulate, name='simulate'),
    path('download_csv/', views.download_csv, name='download_csv'),
    path('export_pdf/', views.export_pdf, name='export_pdf'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('comparison_graph/', views.comparison_graph, name='comparison_graph'),
    path('home/', views.home, name='home'),
    path('applied_algorithms/', views.algorithms, name='algorithms'),
    path('predict/', views.predict, name='predict'),
    path('logout/', views.logout_view, name='logout'),
]
