from django.urls import path

from . import views

app_name = "matcher"

urlpatterns = [
    path("", views.home, name="home"),
    path("history/", views.history, name="history"),
    path("results/", views.latest_result, name="results"),
    path("results/<int:pk>/", views.result_detail, name="result_detail"),
    path("results/<int:pk>/chat/", views.chat, name="chat"),
    path("results/<int:pk>/delete/", views.delete_result, name="delete_result"),
]
