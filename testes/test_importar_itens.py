"""Importar lançamentos como itens: o tipo segue o saldo entre entradas e saídas.
Sem abrir janela: o método roda sobre um formulário de mentira."""
from types import SimpleNamespace

from financeiro import formulario


class Campo:
    def __init__(self, texto=""):
        self.texto = texto

    def GetValue(self):
        return self.texto

    def SetValue(self, texto):
        self.texto = texto


class Tipo:
    def __init__(self, selecao):
        self.selecao = selecao

    def GetSelection(self):
        return self.selecao

    def SetSelection(self, n):
        self.selecao = n


def lanc(id, valor, itens=None):
    return dict(id=id, valor=valor, data_origem="2026-12-08", categoria="",
                descricao="", credor="", devedor="", itens=itens or [])


def importar(selecionados, itens=None, tipo=0):
    form = SimpleNamespace(
        itens=itens or [], tipo=Tipo(tipo), credor=Campo(), devedor=Campo(),
        fala=SimpleNamespace(falar=lambda *a, **k: None))
    form._preencher_itens = lambda *a, **k: None
    form._soma_itens = lambda: round(sum(i["valor"] for i in form.itens), 2)
    form._falar_total = lambda *a, **k: None
    formulario.Formulario.receber_importados(form, selecionados)
    return form


def test_saida_maior_que_entrada_vira_saida_e_abate():
    saida = lanc(1, -100.0, itens=[dict(valor=60.0, categoria="A", descricao="a"),
                                   dict(valor=40.0, categoria="B", descricao="b")])
    entrada = lanc(2, 30.0)
    form = importar([saida, entrada])
    assert form.tipo.GetSelection() == 0
    assert [i["valor"] for i in form.itens] == [60.0, 40.0, -30.0]
    assert form._soma_itens() == 70.0


def test_entrada_maior_que_saida_vira_entrada():
    form = importar([lanc(1, -30.0), lanc(2, 100.0)])
    assert form.tipo.GetSelection() == 1
    assert [i["valor"] for i in form.itens] == [-30.0, 100.0]


def test_so_saidas_continua_igual():
    form = importar([lanc(1, -10.0), lanc(2, -5.5)])
    assert form.tipo.GetSelection() == 0
    assert [i["valor"] for i in form.itens] == [10.0, 5.5]


def test_itens_ja_existentes_mudam_de_sinal_se_o_tipo_virar():
    existentes = [dict(valor=10.0, categoria="", descricao="x")]
    form = importar([lanc(2, 100.0)], itens=existentes, tipo=0)
    assert form.tipo.GetSelection() == 1
    assert [i["valor"] for i in form.itens] == [-10.0, 100.0]
