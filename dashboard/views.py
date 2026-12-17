from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.utils import timezone
from cardapio.models import Pedido
from .forms import FiltroPedidosForm


# ---------- Pedidos ----------

def colunas_da_cozinha():
    """Pedidos de hoje separados por status, do mais antigo para o mais novo"""
    hoje = timezone.localdate()
    colunas = []
    for status in [Pedido.RECEBIDO, Pedido.EM_PREPARO, Pedido.PRONTO]:
        pedidos = Pedido.objects.filter(status=status, criado_em__date=hoje).order_by("criado_em")
        colunas.append({
            "nome": Pedido.STATUS[status],
            "cor": Pedido.CORES[status],
            "pedidos": pedidos,
        })
    return colunas


@login_required
@permission_required("cardapio.change_pedido", raise_exception=True)
def cozinha(request):
    return render(request, "dashboard/cozinha.html", {"colunas": colunas_da_cozinha()})


@login_required
@permission_required("cardapio.change_pedido", raise_exception=True)
def ajax_cozinha(request):
    """Devolve só as colunas da cozinha, para a atualização via AJAX"""
    return render(request, "dashboard/partials/_colunas_cozinha.html", {"colunas": colunas_da_cozinha()})


@login_required
@permission_required("cardapio.change_pedido", raise_exception=True)
def listar_pedidos(request):
    pedidos = Pedido.objects.all().order_by("-criado_em")
    form = FiltroPedidosForm(request.GET)
    total_vendido = None
    filtros = ""  # mantém os filtros nos links da paginação
    if form.is_valid():
        status = form.cleaned_data["status"]
        data = form.cleaned_data["data"]
        q = form.cleaned_data["q"]
        if status:
            pedidos = pedidos.filter(status=status)
        if data:
            pedidos = pedidos.filter(criado_em__date=data)
            # total vendido no dia (pedidos cancelados não contam)
            total_vendido = 0
            for pedido in pedidos:
                if pedido.status != Pedido.CANCELADO:
                    total_vendido += pedido.total
        if q:
            pedidos_nome = pedidos.filter(cliente__first_name__icontains=q)
            pedidos_email = pedidos.filter(cliente__email__icontains=q)
            pedidos = pedidos_nome | pedidos_email
        filtros = f"&status={status}&data={request.GET.get('data', '')}&q={q}"

    paginator = Paginator(pedidos, 10)
    numero_da_pagina = request.GET.get("p")
    pedidos_paginados = paginator.get_page(numero_da_pagina)
    context = {
        "pedidos": pedidos_paginados,
        "form": form,
        "total_vendido": total_vendido,
        "filtros": filtros,
    }
    return render(request, "dashboard/pedidos.html", context)


@login_required
@permission_required("cardapio.change_pedido", raise_exception=True)
def detalhar_pedido(request, id):
    pedido = get_object_or_404(Pedido, id=id)
    return render(request, "dashboard/detalhar_pedido.html", {"pedido": pedido})


def voltar(request, pedido):
    """Volta para a cozinha ou para o detalhe, dependendo de onde veio o clique"""
    if request.POST.get("origem") == "cozinha":
        return redirect("dashboard:cozinha")
    return redirect("dashboard:detalhar-pedido", pedido.id)


@login_required
@permission_required("cardapio.change_pedido", raise_exception=True)
def avancar_pedido(request, id):
    pedido = get_object_or_404(Pedido, id=id)
    if request.method == "POST":
        if pedido.pode_avancar:
            pedido.avancar()
            messages.success(request, f"Pedido #{pedido.id}: {pedido.get_status_display()}.")
        else:
            messages.error(request, f"O pedido #{pedido.id} não pode mais avançar.")
    return voltar(request, pedido)


@login_required
@permission_required("cardapio.change_pedido", raise_exception=True)
def cancelar_pedido(request, id):
    pedido = get_object_or_404(Pedido, id=id)
    if request.method == "POST":
        if pedido.pode_ser_cancelado_por(request.user):
            pedido.cancelar()
            messages.success(request, f"Pedido #{pedido.id} cancelado.")
        else:
            messages.error(request, f"O pedido #{pedido.id} não pode mais ser cancelado.")
    return voltar(request, pedido)
