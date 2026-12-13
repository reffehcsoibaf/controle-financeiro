package br.com.fabioscheffer.controlefinanceiro

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class ArvoreItensTest {
    // Bom Preço (grupo) com dois itens e um subgrupo, e depois o iCloud solto
    private val niveis = listOf(0, 1, 1, 1, 2, 0)

    @Test
    fun grupoEFolhas() {
        assertTrue(ArvoreItens.ehGrupo(niveis, 0))
        assertFalse(ArvoreItens.ehGrupo(niveis, 1))
        assertTrue(ArvoreItens.ehGrupo(niveis, 3))
        assertFalse(ArvoreItens.ehGrupo(niveis, 5))
        assertEquals(4, ArvoreItens.contarFolhas(niveis))
    }

    @Test
    fun filhosDiretosMostramUmNivelPorVez() {
        assertEquals(listOf(0, 5), ArvoreItens.filhosDiretos(niveis, -1))
        assertEquals(listOf(1, 2, 3), ArvoreItens.filhosDiretos(niveis, 0))
        assertEquals(listOf(4), ArvoreItens.filhosDiretos(niveis, 3))
    }

    @Test
    fun numeracaoPorCaminho() {
        assertEquals(listOf("1", "1.1", "1.2", "1.3", "1.3.1", "2"), ArvoreItens.rotulos(niveis))
    }

    @Test
    fun subtotalEFimDoGrupo() {
        val valores = listOf(0.0, 10.0, 5.5, 0.0, 1.0, 3.0)
        assertEquals(16.5, ArvoreItens.subtotal(niveis, valores, 0), 1e-9)
        assertEquals(1.0, ArvoreItens.subtotal(niveis, valores, 3), 1e-9)
        assertEquals(5, ArvoreItens.fimDoGrupo(niveis, 0))
        assertEquals(2, ArvoreItens.fimDoGrupo(niveis, 1))
    }

    @Test
    fun montaArvoreDasLinhasDoBanco() {
        fun linha(id: Long, pai: Long?, ordem: Int, valor: Double, desc: String) = JSONObject()
            .put("id", id).put("lancamento_id", 7).put("ordem", ordem).put("valor", valor)
            .put("descricao", desc).put("categoria", JSONObject.NULL)
            .put("data_original", JSONObject.NULL)
            .put("item_pai_id", pai ?: JSONObject.NULL)
        // fora de ordem de propósito
        val linhas = listOf(
            linha(14, 12, 4, 1.0, "c"),
            linha(10, null, 0, 0.0, "Bom Preço"),
            linha(15, null, 5, 3.0, "iCloud"),
            linha(11, 10, 1, 10.0, "a"),
            linha(12, 10, 3, 0.0, "sub"),
            linha(13, 10, 2, 5.5, "b"),
        )
        val itens = ArvoreItens.montar(linhas)
        assertEquals(listOf("Bom Preço", "a", "b", "sub", "c", "iCloud"), itens.map { it.descricao })
        assertEquals(listOf(0, 1, 1, 1, 2, 0), itens.map { it.nivel })
        assertEquals(19.5, itens.sumOf { it.valor }, 1e-9)
    }

    @Test
    fun itensAntigosSemPaiContinuamPlanos() {
        val linhas = listOf(
            JSONObject().put("id", 1).put("ordem", 0).put("valor", 2.0).put("item_pai_id", JSONObject.NULL),
            JSONObject().put("id", 2).put("ordem", 1).put("valor", 3.0),
        )
        val itens = ArvoreItens.montar(linhas)
        assertEquals(listOf(0, 0), itens.map { it.nivel })
    }

    @Test
    fun detalheMostraGrupoComSubtotal() {
        val l = Lancamento(
            1, "2026-12-01", "2026-12-15", -659.17, "Next", "Cartão", null, null, null, "(múltiplas)", false,
            itens = listOf(
                Item(0.0, null, "Bom Preço", null, 0),
                Item(10.0, "Alimentação", "Arroz", null, 1),
                Item(5.0, "Alimentação", "Feijão", null, 1),
                Item(3.0, "Assinatura", "iCloud", null, 0),
            ),
        )
        assertEquals(3, l.quantidadeItens)
        val frases = Formatacao.itensDoDetalhe(l)
        assertEquals(4, frases.size)
        assertTrue(frases[0].startsWith("Grupo 1: Bom Preço, subtotal"))
        assertTrue(frases[1].startsWith("Item 1.1: Arroz"))
        assertTrue(frases[3].startsWith("Item 2: iCloud"))
        assertEquals("Arroz / Feijão / iCloud", Regras.descricaoDe(l))
    }

    @Test
    fun idaEVoltaOffline() {
        val d = DadosNovo(
            dataOrigem = "2026-12-01", dataVencimento = null, valor = -18.0, banco = null, forma = null,
            estabelecimento = null, categoria = "(múltiplas)", credor = null, devedor = null, descricao = null,
            pago = false, parcela = null,
            itens = listOf(Item(0.0, null, "Grupo", null, 0), Item(18.0, "A", "x", null, 1)),
        )
        val de = Offline.dadosDeJson(Offline.dadosParaJson(d))
        assertEquals(listOf(0, 1), de.itens.map { it.nivel })
    }
}
