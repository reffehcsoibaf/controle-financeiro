package br.com.fabioscheffer.controlefinanceiro

import org.json.JSONObject

/**
 * Itens em árvore (item dentro de item), no mesmo desenho do site: uma lista plana em pré-ordem, em que
 * cada item tem um nível (0 = raiz). Um grupo é um item seguido de itens de nível maior; no banco ele
 * vale 0 e os filhos apontam para ele por item_pai_id, então a soma de todos continua sendo o total.
 */
object ArvoreItens {
    /** O item i é grupo se o próximo tem nível maior. */
    fun ehGrupo(niveis: List<Int>, i: Int): Boolean = i + 1 < niveis.size && niveis[i + 1] > niveis[i]

    /** Quantos itens têm valor de verdade (os grupos não contam). */
    fun contarFolhas(niveis: List<Int>): Int = niveis.indices.count { !ehGrupo(niveis, it) }

    /** Numeração por caminho: "1", "2", "2.1", "2.1.1". */
    fun rotulos(niveis: List<Int>): List<String> {
        val contadores = ArrayList<Int>()
        return niveis.map { nv ->
            val n = nv.coerceIn(0, contadores.size)
            while (contadores.size > n + 1) contadores.removeAt(contadores.size - 1)
            if (contadores.size == n) contadores.add(0)
            contadores[n] = contadores[n] + 1
            contadores.joinToString(".")
        }
    }

    /** Posição logo depois do último descendente do item i (i + 1 se não for grupo). */
    fun fimDoGrupo(niveis: List<Int>, i: Int): Int {
        var f = i + 1
        while (f < niveis.size && niveis[f] > niveis[i]) f++
        return f
    }

    /** Soma dos valores dos itens que estão dentro do grupo i. */
    fun subtotal(niveis: List<Int>, valores: List<Double>, i: Int): Double =
        (i + 1 until fimDoGrupo(niveis, i)).sumOf { if (ehGrupo(niveis, it)) 0.0 else valores[it] }

    /** Posições dos itens logo abaixo do grupo (-1 = raiz), na ordem. */
    fun filhosDiretos(niveis: List<Int>, grupo: Int): List<Int> {
        val nivel = if (grupo < 0) 0 else niveis[grupo] + 1
        val ini = grupo + 1
        val fim = if (grupo < 0) niveis.size else fimDoGrupo(niveis, grupo)
        return (ini until fim).filter { niveis[it] == nivel }
    }

    /** Níveis normalizados: o primeiro é 0 e ninguém pula um nível. */
    fun normalizar(niveis: List<Int>): List<Int> {
        var anterior = -1
        return niveis.map { nv ->
            val n = nv.coerceIn(0, anterior + 1)
            anterior = n
            n
        }
    }

    /**
     * Monta a lista plana em pré-ordem a partir das linhas da tabela (cada uma com id e item_pai_id),
     * ordenadas por ordem e depois por id. Linha cujo pai não existe vira raiz.
     */
    fun montar(linhas: List<JSONObject>): List<Item> {
        if (linhas.isEmpty()) return emptyList()
        val ids = linhas.map { it.getLong("id") }.toSet()
        fun pai(o: JSONObject): Long? = if (o.isNull("item_pai_id")) null else o.optLong("item_pai_id").takeIf { it in ids }
        val ordenadas = linhas.sortedWith(compareBy({ if (it.isNull("ordem")) 0 else it.optInt("ordem") }, { it.getLong("id") }))
        val filhos = ordenadas.groupBy { pai(it) }
        val saida = ArrayList<Item>()
        fun visitar(o: JSONObject, nivel: Int, visitados: MutableSet<Long>) {
            val id = o.getLong("id")
            if (!visitados.add(id)) return
            saida += Lancamento.itemDe(o).copy(nivel = nivel)
            filhos[id].orEmpty().forEach { visitar(it, nivel + 1, visitados) }
        }
        val visitados = HashSet<Long>()
        filhos[null].orEmpty().forEach { visitar(it, 0, visitados) }
        // Qualquer linha que ficou de fora (ciclo) entra como raiz, para nunca sumir valor.
        ordenadas.filter { it.getLong("id") !in visitados }.forEach { visitar(it, 0, visitados) }
        return saida
    }
}
