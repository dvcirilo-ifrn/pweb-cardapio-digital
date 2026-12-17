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
