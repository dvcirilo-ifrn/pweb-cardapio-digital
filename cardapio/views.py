from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Categoria, Produto
from .forms import QuantidadeForm


def index(request):
    busca = request.GET.get("q", "")
    # cada seção do cardápio tem uma categoria e os seus produtos
    secoes = []
    for categoria in Categoria.objects.all():
        produtos = Produto.objects.filter(categoria=categoria)
        if busca:
            produtos = produtos.filter(nome__icontains=busca)
        if produtos:
            secoes.append({"categoria": categoria, "produtos": produtos})
    context = {
        "secoes": secoes,
        "busca": busca,
    }
    return render(request, "cardapio/index.html", context)


def detalhar_produto(request, id):
    produto = get_object_or_404(Produto, id=id)
    form = QuantidadeForm()
    return render(request, "cardapio/detalhar_produto.html", {"produto": produto, "form": form})


@login_required
def adicionar_a_sacola(request, id):
    if request.method == "POST":
        produto = get_object_or_404(Produto, id=id)
        form = QuantidadeForm(request.POST)
        if not produto.disponivel:
            messages.error(request, f"{produto.nome} está indisponível no momento.")
        elif form.is_valid():
            # A sacola fica na sessão no formato {id_do_produto: quantidade}
            # As chaves são strings (o JSON não aceita int como chave)
            sacola = request.session.get("sacola", {})
            quantidade = sacola.get(str(produto.id), 0) + form.cleaned_data["quantidade"]
            if quantidade > 20:
                quantidade = 20
            sacola[str(produto.id)] = quantidade
            request.session["sacola"] = sacola
            messages.success(request, f"{produto.nome} adicionado à sacola!")
        else:
            messages.error(request, "Quantidade inválida! Escolha de 1 a 20.")
    return redirect("cardapio:index")


def itens_da_sacola(request):
    """Monta a lista de itens da sacola (guardada na sessão) com os produtos do BD"""
    sacola = request.session.get("sacola", {})
    produtos = Produto.objects.filter(id__in=sacola.keys())
    itens = []
    for produto in produtos:
        quantidade = sacola[str(produto.id)]
        itens.append({
            "produto": produto,
            "quantidade": quantidade,
            "subtotal": produto.preco * quantidade,
        })
    return itens


@login_required
def sacola(request):
    itens = itens_da_sacola(request)
    total = 0
    for item in itens:
        total += item["subtotal"]
    context = {
        "itens": itens,
        "total": total,
    }
    return render(request, "cardapio/sacola.html", context)


@login_required
def alterar_quantidade(request, id):
    if request.method == "POST":
        form = QuantidadeForm(request.POST)
        sacola = request.session.get("sacola", {})
        if form.is_valid() and str(id) in sacola:
            sacola[str(id)] = form.cleaned_data["quantidade"]
            request.session["sacola"] = sacola
        else:
            messages.error(request, "Quantidade inválida! Escolha de 1 a 20.")
    return redirect("cardapio:sacola")


@login_required
def remover_da_sacola(request, id):
    if request.method == "POST":
        sacola = request.session.get("sacola", {})
        if str(id) in sacola:
            del sacola[str(id)]
            request.session["sacola"] = sacola
            messages.success(request, "Item removido da sacola.")
    return redirect("cardapio:sacola")
