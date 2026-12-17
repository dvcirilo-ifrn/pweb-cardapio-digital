from django import forms


class QuantidadeForm(forms.Form):
    quantidade = forms.IntegerField(min_value=1, max_value=20, initial=1)
