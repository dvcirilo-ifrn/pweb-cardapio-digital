from django.urls import path
from . import views

# namespace para urls
# permite usar urls do tipo 'app_name:name'
# Ex. 'cardapio:index'
app_name = "cardapio"
urlpatterns = [
    path("", views.index, name="index"),
    path("produtos/<int:id>/", views.detalhar_produto, name="detalhar-produto"),
    path("sacola/adicionar/<int:id>/", views.adicionar_a_sacola, name="adicionar"),
]
