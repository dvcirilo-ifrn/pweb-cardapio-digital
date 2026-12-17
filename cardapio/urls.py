from django.urls import path
from . import views

# namespace para urls
# permite usar urls do tipo 'app_name:name'
# Ex. 'cardapio:index'
app_name = "cardapio"
urlpatterns = [
    path("", views.index, name="index"),
]
