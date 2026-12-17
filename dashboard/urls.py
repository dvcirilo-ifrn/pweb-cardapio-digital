from django.urls import path
from . import views

# namespace para urls
# permite usar urls do tipo 'app_name:name'
# Ex. 'dashboard:cozinha'
app_name = "dashboard"
urlpatterns = [
    path("", views.cozinha, name="cozinha"),
    path("cozinha/colunas/", views.ajax_cozinha, name="ajax-cozinha"),
    path("pedidos/", views.listar_pedidos, name="pedidos"),
    path("pedidos/<int:id>/", views.detalhar_pedido, name="detalhar-pedido"),
    path("pedidos/<int:id>/avancar/", views.avancar_pedido, name="avancar-pedido"),
    path("pedidos/<int:id>/cancelar/", views.cancelar_pedido, name="cancelar-pedido"),
]
