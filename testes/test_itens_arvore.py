"""Item dentro de item: leitura do servidor, nível guardado, envio e exibição."""
import pytest

from financeiro import planilha, regras
from financeiro.banco import Banco
from financeiro.nuvem import converter

NIVEIS = [dict(nivel=n) for n in (0, 1, 1, 1, 2, 0)]


def servidor(itens):
    return converter(dict(
        lancamentos=[dict(id=7, valor=-19.5, pago=False, data_origem="2026-12-01",
                          data_vencimento=None, updated_at="v1")],
        itens=itens, pagamentos=[], contas=[], documentos=[], opcoes=[],
        correcoes_ia=[]))


def linha(i, pai, ordem, valor, desc):
    return dict(id=i, lancamento_id=7, ordem=ordem, valor=valor, descricao=desc,
                categoria=None, data_original=None, item_pai_id=pai)


LINHAS = [  # fora de ordem de propósito
    linha(14, 12, 4, 1.0, "c"), linha(10, None, 0, 0.0, "Bom Preço"),
    linha(15, None, 5, 3.0, "iCloud"), linha(11, 10, 1, 10.0, "a"),
    linha(12, 10, 3, 0.0, "sub"), linha(13, 10, 2, 5.5, "b")]


@pytest.fixture
def banco(tmp_path):
    b = Banco(str(tmp_path / "o.db"))
    yield b
    b.fechar()


def test_grupos_folhas_e_rotulos():
    assert regras.eh_grupo(NIVEIS, 0) and regras.eh_grupo(NIVEIS, 3)
    assert not regras.eh_grupo(NIVEIS, 1) and not regras.eh_grupo(NIVEIS, 5)
    assert regras.contar_folhas(NIVEIS) == 4
    assert regras.rotulos_dos_itens(NIVEIS) == ["1", "1.1", "1.2", "1.3", "1.3.1", "2"]
    assert regras.fim_do_grupo(NIVEIS, 0) == 5
    valores = [0, 10, 5.5, 0, 1, 3]
    assert regras.subtotal_do_grupo(NIVEIS, valores, 0) == 16.5


def test_servidor_vira_arvore_em_pre_ordem():
    itens = servidor(LINHAS)["itens"]
    assert [i["descricao"] for i in itens] == [
        "Bom Preço", "a", "b", "sub", "c", "iCloud"]
    assert [i["nivel"] for i in itens] == [0, 1, 1, 1, 2, 0]
    assert round(sum(i["valor"] for i in itens), 2) == 19.5


def test_nivel_sobrevive_ao_banco_local_e_vai_no_envio(banco):
    banco.substituir_tudo(servidor(LINHAS), "t")
    l = banco.lancamentos()[0]
    assert [i["nivel"] for i in l["itens"]] == [0, 1, 1, 1, 2, 0]
    # Editar e salvar de novo (como o formulário faz) mantém a estrutura
    banco.salvar_lancamento(
        {c: l[c] for c in ("data_origem", "data_vencimento", "valor", "banco",
                           "estabelecimento", "forma", "descricao", "categoria",
                           "credor", "devedor", "pago")},
        [dict(valor=i["valor"], categoria=i["categoria"], descricao=i["descricao"],
              data_original=i["data_original"], nivel=i["nivel"])
         for i in l["itens"]], lancamento_id=l["id"])
    envio = [p for p in banco.envios()
             if p["lancamento_id"] == l["id"]][0]
    assert [i["nivel"] for i in envio["itens"]] == [0, 1, 1, 1, 2, 0]


def test_banco_antigo_ganha_a_coluna(tmp_path):
    import sqlite3
    caminho = str(tmp_path / "antigo.db")
    con = sqlite3.connect(caminho)
    con.execute("CREATE TABLE itens (id INTEGER PRIMARY KEY, lancamento_id INTEGER "
                "NOT NULL, ordem INTEGER, valor REAL NOT NULL, categoria TEXT, "
                "descricao TEXT, data_original TEXT)")
    con.commit()
    con.close()
    b = Banco(caminho)
    colunas = {r["name"] for r in b._con.execute("PRAGMA table_info(itens)")}
    assert "nivel" in colunas
    b.fechar()


def test_planilha_grava_grupo_e_item_com_caminho():
    l = dict(id=1, valor=-19.5, pago=False, data_origem="2026-12-01",
             data_vencimento=None, banco="", estabelecimento="", forma="",
             parcela="", descricao="", categoria="", credor="", devedor="",
             pagamentos=[],
             itens=[dict(valor=v, descricao=d, categoria="", data_original=None,
                         nivel=n) for v, d, n in (
                 (0, "G", 0), (10, "a", 1), (5, "b", 1), (4.5, "x", 0))])
    tipos = [linha[-1] for linha in planilha._linhas_de(l)]
    assert tipos == ["Principal", "Grupo 1", "Item 1.1", "Item 1.2", "Item 2"]


def test_janela_de_itens_mostra_um_nivel_por_vez():
    from financeiro import dialogos
    itens = [dict(nivel=n) for n in (0, 1, 1, 1, 2, 0)]
    assert dialogos.filhos_diretos(itens, -1) == [0, 5]   # grupo e o item solto
    assert dialogos.filhos_diretos(itens, 0) == [1, 2, 3]  # dentro do grupo
    assert dialogos.filhos_diretos(itens, 3) == [4]        # subgrupo
