from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Row, Column, Submit
from cardapio.models import Pedido


class FiltroPedidosForm(forms.Form):
    status = forms.ChoiceField(required=False)
    data = forms.DateField(required=False, label="Dia", widget=forms.DateInput(attrs={"type": "date"}))
    q = forms.CharField(required=False, label="Cliente", widget=forms.TextInput(attrs={"placeholder": "Nome ou e-mail"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # opção "Todos" + os status do pedido
        self.fields["status"].choices = [("", "Todos")] + list(Pedido.STATUS.items())
        self.helper = FormHelper()
        self.helper.form_method = "get"
        self.helper.layout = Layout(
            Row(
                Column("status", css_class="col-md-3"),
                Column("data", css_class="col-md-3"),
                Column("q", css_class="col-md-4"),
                Column(Submit("filtrar", "Filtrar", css_class="btn btn-danger w-100 mt-md-4"), css_class="col-md-2"),
            )
        )
