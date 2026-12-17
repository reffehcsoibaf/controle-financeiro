"""A lista só troca o que mudou, e o resultado é igual a redesenhar tudo.
Janelas de verdade, sempre ocultas."""
import pytest
import wx

from financeiro.banco import Banco
from financeiro.janela import Janela
from financeiro.nuvem import converter


@pytest.fixture(scope="module")
def app():
    aplicativo = wx.App(False)
    yield aplicativo
    del aplicativo


def _lanc(i, **extra):
    d = dict(id=i, valor=-1.0 - i, descricao="L%d" % i, pago=False,
             data_origem="2026-10-%02d" % (1 + i % 28))
    d.update(extra)
    return d


def _banco(pasta, n):
    banco = Banco(str(pasta / "t.db"))
    banco.substituir_tudo(converter(dict(
        lancamentos=[_lanc(i) for i in range(1, n + 1)],
        itens=[], pagamentos=[], contas=[], documentos=[], opcoes=[])), "agora")
    return banco


def _conteudo(janela):
    lista = janela.lista
    return [(tuple(lista.GetItemText(n, c) for c in range(lista.GetColumnCount())),
             lista.IsItemChecked(n)) for n in range(lista.GetItemCount())]


def _esperado(janela):
    return [(tuple(t), l["pago"])
            for t, l in zip(janela._linhas, janela.visiveis)]


@pytest.fixture
def janela(app, tmp_path, monkeypatch):
    monkeypatch.setenv("FINANCEIRO_DADOS", str(tmp_path))
    janela = Janela(_banco(tmp_path, 60), None)
    yield janela
    janela.banco.fechar()
    janela.Destroy()


def test_lista_igual_depois_de_cada_tipo_de_mudanca(janela):
    banco = janela.banco
    assert _conteudo(janela) == _esperado(janela)
    banco.excluir_lancamento(janela.visiveis[0]["id"])             # some no topo
    janela.recarregar()
    assert _conteudo(janela) == _esperado(janela)
    banco.excluir_lancamento(janela.visiveis[30]["id"])            # some no meio
    banco.excluir_lancamento(janela.visiveis[10]["id"])
    janela.recarregar()
    assert _conteudo(janela) == _esperado(janela)
    banco.marcar_pago(janela.visiveis[5]["id"], True)              # muda uma linha
    banco.marcar_pago(janela.visiveis[40]["id"], True)
    janela.recarregar()
    assert _conteudo(janela) == _esperado(janela)
    assert sum(p for _, p in _conteudo(janela)) == 2
    assert janela.lista.GetItemCount() == len(janela.visiveis) == 57


def test_filtro_que_esvazia_e_volta(janela):
    janela.cx_situacao.SetSelection(1)                             # pendentes
    janela._ao_filtro(None)
    assert _conteudo(janela) == _esperado(janela)
    janela.cx_tipo.SetSelection(1)                                 # entradas: nenhuma
    janela._ao_filtro(None)
    assert janela.lista.GetItemCount() == 0
    janela.cx_tipo.SetSelection(0)
    janela._ao_filtro(None)
    assert janela.lista.GetItemCount() == 60
    assert _conteudo(janela) == _esperado(janela)


def test_mudanca_grande_redesenha_tudo(janela):
    for l in list(janela.visiveis)[:50]:
        janela.banco.excluir_lancamento(l["id"])
    janela.recarregar()
    assert janela.lista.GetItemCount() == 10
    assert _conteudo(janela) == _esperado(janela)
