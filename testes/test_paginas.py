"""Páginas da tabela. Janelas de verdade, sempre ocultas."""
import pytest
import wx

from financeiro import preferencias
from financeiro.banco import Banco
from financeiro.janela import Janela
from financeiro.nuvem import converter


@pytest.fixture(scope="module")
def app():
    aplicativo = wx.App(False)
    yield aplicativo
    del aplicativo


def _banco(pasta, n):
    banco = Banco(str(pasta / "t.db"))
    banco.substituir_tudo(converter(dict(
        lancamentos=[dict(id=i, valor=-1.0 if i % 2 else 2.0, descricao="L%d" % i,
                          pago=False, data_origem="2026-10-%02d" % (1 + i % 28))
                     for i in range(1, n + 1)],
        itens=[], pagamentos=[], contas=[], documentos=[], opcoes=[])), "agora")
    return banco


@pytest.fixture
def janela(app, tmp_path, monkeypatch):
    monkeypatch.setenv("FINANCEIRO_DADOS", str(tmp_path))
    preferencias.salvar_por_pagina(10)
    janela = Janela(_banco(tmp_path, 25), None)
    falas = []
    janela.fala.falar = lambda texto, interromper=False: falas.append(texto)
    janela.falas = falas
    yield janela
    janela.banco.fechar()
    janela.Destroy()


def _descricoes(janela):
    return [janela.lista.GetItemText(n, 1)
            for n in range(janela.lista.GetItemCount())]


def test_mostra_so_a_primeira_pagina_e_soma_tudo(janela):
    assert janela.lista.GetItemCount() == 10
    assert len(janela.filtrados) == 25 and len(janela.visiveis) == 10
    assert janela._paginas() == 3
    resumo = janela.resumo.GetLabel()
    assert resumo.startswith("Página 1 de 3, lançamentos 1 a 10 de 25.")
    assert "25 lançamentos" in resumo          # o total é de todos os filtrados


def test_navega_entre_as_paginas(janela):
    janela._proxima_pagina(None)
    assert janela.pagina == 1 and janela.lista.GetItemCount() == 10
    assert janela.lista.GetFirstSelected() == 0
    assert janela.falas[-1] == "Página 2 de 3, lançamentos 11 a 20 de 25."
    janela._ultima_pagina(None)
    assert janela.pagina == 2 and janela.lista.GetItemCount() == 5
    janela._proxima_pagina(None)
    assert janela.falas[-1] == "Já está na última página."
    janela._primeira_pagina(None)
    assert janela.pagina == 0
    janela._pagina_anterior(None)
    assert janela.falas[-1] == "Já está na primeira página."
    todas = []
    for _ in range(3):
        todas += [l["id"] for l in janela.visiveis]
        janela._proxima_pagina(None)
    assert todas == [l["id"] for l in janela.filtrados]


def test_filtro_volta_a_primeira_pagina(janela):
    janela._ultima_pagina(None)
    janela.cx_tipo.SetSelection(2)             # saídas
    janela._ao_filtro(None)
    assert janela.pagina == 0
    assert len(janela.filtrados) == 13 and janela.lista.GetItemCount() == 10


def test_marcar_pago_mantem_a_pagina(janela):
    janela._proxima_pagina(None)
    alvo = janela.visiveis[3]["id"]
    janela._selecionar_id(alvo)
    janela._alternar_pago(None)
    assert janela.pagina == 1
    assert janela.lancamento_atual()["id"] == alvo
    assert janela.lancamento_atual()["pago"] is True


def test_selecionar_lancamento_de_outra_pagina(janela):
    ultimo = janela.filtrados[-1]["id"]
    assert janela._selecionar_id(ultimo)
    assert janela.pagina == 2
    assert janela.lancamento_atual()["id"] == ultimo
    assert not janela._selecionar_id(999999)


def test_mudar_o_tamanho_da_pagina_fica_no_mesmo_lancamento(janela):
    janela._ultima_pagina(None)
    alvo = janela.visiveis[2]["id"]
    janela._selecionar_id(alvo)
    janela._trocar_por_pagina(5)
    assert janela._paginas() == 5 and preferencias.ler_por_pagina() == 5
    assert janela.lancamento_atual()["id"] == alvo
    janela._trocar_por_pagina(0)               # 0 mostra tudo
    assert janela.lista.GetItemCount() == 25 and janela._paginas() == 1
    assert "Página" not in janela.resumo.GetLabel()
    janela._proxima_pagina(None)
    assert janela.falas[-1] == "Há só uma página."


def test_excluir_a_ultima_linha_da_ultima_pagina_recua(janela):
    janela._ultima_pagina(None)
    for l in list(janela.visiveis):
        janela.banco.excluir_lancamento(l["id"])
    janela.recarregar()
    assert janela.pagina == 1 and janela._paginas() == 2
    assert janela.lista.GetItemCount() == 10


def test_reabrir_volta_a_mesma_pagina(janela, tmp_path):
    janela._proxima_pagina(None)
    alvo = janela.visiveis[4]["id"]
    janela._selecionar_id(alvo)
    janela.Close()
    wx.GetApp().ProcessPendingEvents()
    nova = Janela(janela.banco, None)
    assert nova.pagina == 1 and nova.lancamento_atual()["id"] == alvo
    nova.Destroy()


def test_preferencia_invalida_volta_ao_padrao(tmp_path, monkeypatch):
    monkeypatch.setenv("FINANCEIRO_DADOS", str(tmp_path))
    assert preferencias.ler_por_pagina() == 200
    (tmp_path / "preferencias.json").write_text('{"por_pagina": "x"}')
    assert preferencias.ler_por_pagina() == 200
    preferencias.salvar_por_pagina(0)
    assert preferencias.ler_por_pagina() == 0
