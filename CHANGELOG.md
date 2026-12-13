# Changelog — Controle Financeiro

Todas as mudanças relevantes do app ficam registradas aqui, da mais recente para a mais antiga.
O número de versão aparece no rodapé do próprio app, então é sempre possível conferir qual versão
está publicada e comparar com o que está descrito aqui.

## v1.21.0 — 12/12/2026

- **Item dentro de item (grupos).** Um lançamento com vários itens agora pode ter **grupos**: um item
  que contém outros itens, e até grupos dentro de grupos. No formulário há os botões "Adicionar Grupo"
  e, dentro de cada grupo, "Adicionar item neste grupo" e "Adicionar grupo dentro". O grupo mostra o
  subtotal dos itens dele; remover um grupo remove também o que está dentro.
- **Importar Lançamentos preserva a estrutura.** Ao importar um lançamento que já é composto (por
  exemplo, uma compra de mercado com vários itens) dentro de outro (por exemplo, a quitação da fatura
  do cartão), ele entra como um grupo com os itens dentro, em vez de ficar tudo misturado numa lista só.
  A data da compra de origem continua guardada em cada item.
- **Na lista de lançamentos** os itens aparecem recuados por nível, numerados por caminho (Item 2.1 é
  o primeiro item do grupo 2), e cada grupo mostra o subtotal. A contagem "N itens" conta só os itens
  com valor.
- **Planilha (XLSX).** A exportação grava "Grupo 2" e "Item 2.1" na coluna Tipo, e a importação
  reconstrói a árvore. Planilhas antigas continuam funcionando.
- **Importar Lançamentos decide o tipo pelo saldo.** Os itens importados entram com o sinal da direção
  do dinheiro (entrada +, saída −) e o lançamento passa a ser Saída se saiu mais do que entrou, ou
  Entrada se entrou mais; em empate, mantém o tipo atual. Saída continua saída e o valor final é o saldo.
- **Os totais não mudam.** O grupo vale 0 no banco; quem tem valor são os itens dentro dele. A soma de
  todas as linhas continua sendo o total do lançamento, então saldo, limite do cartão e os apps Android
  e Windows seguem corretos. Banco: nova coluna `item_pai_id` em `financeiro_itens_lancamento`.

## v1.20.3 — 16/11/2026

- **Link para baixar o app Android.** A tela de login e o cabeçalho do app agora têm um link que baixa
  sempre a versão mais recente do Controle Financeiro para Android (endereço fixo `/baixar/android`).

## v1.20.2 — 31/10/2026

- **Link para baixar o programa para Windows.** A tela de login e o cabeçalho do app agora têm um
  link que baixa sempre a versão mais recente do Controle Financeiro para Windows.

## v1.20.1 — 30/10/2026

- **Correção: a data original dos itens se perdia ao editar.** Itens vindos de "Importar
  Lançamentos" guardam a data do lançamento de origem, mas editar e salvar o lançamento apagava
  essa data de todos os itens. Agora ela é preservada. Datas já perdidas em edições anteriores não
  voltam sozinhas.

## v1.20.0 — 22/09/2026

- **Nova reserva gratuita de IA na leitura de documentos: Cloudflare Workers AI.** A ordem passa
  a ser: Gemini (grátis) → Cloudflare Workers AI (grátis, com limite diário) → Anthropic (paga).
  A Anthropic só é usada se os dois gratuitos falharem — evita gastar crédito pago quando o Gemini
  fica indisponível ou sem cota. O Workers AI roda na própria Cloudflare, sem chave de API
  (binding `AI` no `wrangler.jsonc`), com Gemma 4 como modelo principal e Llama 4 Scout como
  reserva. Foto e texto/XML vão direto para o modelo; PDF é convertido em texto antes (PDF
  escaneado, só imagem, não é lido por ele e segue para a Anthropic). Quando o limite gratuito
  diário acaba, a chamada só dá erro e o app segue para a Anthropic — sem cobrança surpresa.

## v1.19.0 — 08/09/2026

- **Pagamento de Fatura de Cartão: gatilho trocado de checkbox para Categoria.** Em vez de marcar
  uma caixa separada, o app agora detecta automaticamente pela **Categoria "Cartão de crédito"**
  (a mesma que já era usada por hábito nesse tipo de lançamento) — assim que ela é escolhida, o
  campo "Cartão a quitar" aparece sozinho. Com um só cartão de crédito configurado, ele já vem
  pré-selecionado. O campo nunca some sozinho: se a categoria bater mas nenhum cartão for
  escolhido, o lançamento é salvo normalmente, sem vínculo, sem bloquear nada. O cartão já
  selecionado como Banco/Cartão principal do lançamento não aparece como opção (evita "pagar o
  cartão com ele mesmo"). O checkbox antigo foi removido.

## v1.18.2 — 08/09/2026

- **Pagamento de Fatura de Cartão**: o lançamento espelho criado automaticamente no cartão agora
  herda a **Data de Vencimento**, a **Forma de Pagamento** e a **Categoria** do lançamento
  principal (antes ficavam em branco / com um valor fixo). Corrige o caso do lançamento espelho
  chegar faltando essas informações.

## v1.18.1 — 08/09/2026

- **Confirmação por voz ao ativar/desativar "Pagamento de Fatura de Cartão"**: marcar ou desmarcar
  a caixa agora é anunciado por voz ("Pagamento de fatura de cartão ativado/desativado"), para
  confirmar que a marcação realmente registrou antes de salvar — evita o caso de a caixa parecer
  marcada mas não estar, silenciosamente.

## v1.18.0 — 07/09/2026

- **Importar Lançamentos**: nova opção na seção Itens do Lançamento (📥 Importar Lançamentos) para
  consolidar vários lançamentos antigos (ex.: pequenas dívidas com uma pessoa) dentro de um novo
  lançamento — cada um vira um item, com Credor/Devedor preenchidos automaticamente quando
  combinam. Os lançamentos originais são excluídos ao salvar (com confirmação explícita antes),
  evitando duplicar valores; documentos anexados a eles são automaticamente re-vinculados ao novo
  lançamento consolidado, e a data original de cada um é preservada junto do item (visível no
  formulário, na tabela ao expandir itens, e na exportação XLSX).
- **Pagamento de Fatura de Cartão vinculado**: novo checkbox no formulário ("💳 Este lançamento é o
  pagamento de uma fatura de cartão de crédito") que, ao ser marcado com um cartão selecionado, cria
  automaticamente um segundo lançamento de entrada naquele cartão — recuperando o limite sem
  precisar lançar os dois separadamente como antes. Os dois lançamentos ficam vinculados: um selo 🔗
  na tabela permite pular de um para o outro, e excluir um deles oferece a opção de excluir os dois
  juntos. Só se aplica ao criar um lançamento novo, não ao editar.
- Requer rodar a migração SQL `migracao_2026-09-07_importar_e_fatura_cartao.sql` no Supabase antes
  de usar estas duas funcionalidades (adiciona as colunas `data_original` em
  `financeiro_itens_lancamento` e `lancamento_vinculado_id` em `financeiro_lancamentos`).

## v1.17.0 — 04/09/2026

- **Resumo em Tempo Real agora começa recolhido**: o painel fixo no topo (Total Geral, Total Pago,
  Total Pendente e Registros visíveis) não aparece mais expandido automaticamente ao carregar a
  página. Um botão **"Mostrar resumo"**, ao lado do título, expande o painel; vira **"Ocultar
  resumo"** quando expandido, para recolher de novo. Cada exibição/ocultação é anunciada por voz
  para quem usa leitor de tela. O painel volta a ficar recolhido a cada novo carregamento da página.

## v1.16.2 — 23/08/2026

### Correção: atalhos Alt+ não funcionavam com teclado Bluetooth no iPhone/iPad

- **Causa raiz:** os atalhos globais (Alt+1 a Alt+6 para trocar de aba, e
  Alt+S, Alt+L, Alt+P, Alt+E, Alt+X) liam a tecla pressionada via `e.key`,
  que reflete o **caractere produzido**. No Windows isso não é problema, mas
  em teclados Apple a tecla Option — que faz o papel do Alt — **troca o
  caractere gerado** (ex.: Option+1 produz "¡", Option+S produz "ß").
  Resultado: nenhum atalho Alt+ funcionava no iPhone/iPad com teclado
  Bluetooth.
- **Correção:** todos os atalhos Alt+ agora leem `e.code`/`ev.code` em vez
  de `e.key`. `e.code` identifica a **tecla física** (ex.: `"Digit1"`,
  `"KeyS"`) e não é afetado por nenhum modificador ou layout de teclado — o
  mesmo atalho funciona de forma idêntica no Windows/NVDA e no
  iPhone/iPad/VoiceOver.
- Nenhuma tecla de atalho mudou de lugar; apenas a forma de detectá-la.
- Atualizada a Wiki com uma nota explicando a compatibilidade com teclado
  Bluetooth no iPhone/iPad.
- Nenhuma mudança de banco de dados nesta versão.

## v1.16.1 — 22/08/2026

- **Quantidade/peso nos itens lidos por IA**: quando uma nota fiscal com múltiplos itens mostra a
  quantidade (ex.: "2 UN") ou o peso (ex.: "0,536 kg") de cada produto, essa informação agora entra
  automaticamente na Descrição daquele item, junto com o nome do produto — antes ela era descartada
  pela leitura da IA. Só é preenchida quando o documento mostra esse dado explicitamente.

## v1.16.0 — 16/08/2026

- **Validação de soma de itens ao preencher com IA**: quando o formulário é preenchido a partir de
  um documento lido pela IA, a soma dos valores dos itens múltiplos não pode mais exceder o valor
  total extraído do documento — o app avisa e trunca o valor para o máximo permitido. Isso previne
  erros de digitação que resultariam em um lançamento maior do que o documento original.
- **Rótulos simplificados para itens**: o campo de valor dos itens agora usa rótulos mais diretos
  — "Valor do item 1", "Valor do item 2", etc. — removendo o contorno verboso anterior.

## v1.15.1 — 11/08/2026

- **Seletor "Itens por página" movido para a tabela de Lançamentos**: para deixar consistente com
  as demais tabelas do app (que já tinham seu próprio seletor logo abaixo delas), o controle que
  antes ficava isolado na aba Configurações → Exibição agora vive junto da paginação da tabela de
  Lançamentos, ao lado dos botões Primeira/Anterior/Próxima/Última. A seção "Exibição" foi
  removida de Configurações, já que não tinha mais nada além desse controle.
  - Comportamento e preferência salva no navegador continuam os mesmos — só mudou onde o
    controle aparece.

## v1.15.0 — 11/08/2026

- **Retrair/expandir itens de lançamentos múltiplos**: na tabela de Lançamentos, o selo "N itens"
  de um lançamento múltiplo agora é um botão — clique para expandir e ver as sub-linhas de cada
  item, ou para retrair de volta e deixar a tabela mais compacta. Por padrão os itens começam
  retraídos.
  - Novos botões **Expandir todos** e **Retrair todos** no cabeçalho da tabela de Lançamentos,
    para abrir ou fechar de uma vez os itens de todos os lançamentos múltiplos visíveis.
  - Acessível: o botão usa `aria-expanded` e o leitor de tela anuncia quando os itens são
    expandidos ou retraídos.
- **Paginação padronizada em todas as tabelas**: além da tabela de Lançamentos (que já tinha),
  agora também têm paginação com as mesmas opções — **10, 25, 50, 100, 200 ou Todos** — as
  tabelas de:
  - **Documentos** guardados na nuvem.
  - **Correções Aprendidas (IA)**.
  - **Gerenciar Listas** (uma paginação independente por campo: Banco/Cartão, Categoria, Credor,
    Devedor, Forma de Pagamento, Estabelecimento).
  - **Contas e Cartões** (aba Saldos).
  - A preferência de itens por página é salva por tabela no navegador, e a navegação (Primeira/
    Anterior/Próxima/Última) segue o mesmo padrão visual já usado em Lançamentos.

## v1.14.0 — 08/08/2026

- **Pagamento dividido entre bancos/cartões**: um novo link "Dividir pagamento?", logo abaixo do
 campo Banco/Cartão no formulário de Novo Lançamento, revela uma seção "Pagamento" onde é
 possível registrar que a mesma compra foi paga fracionada entre duas ou mais contas/cartões/formas
 — o caso típico é uma nota fiscal que saiu parte no débito de um banco, parte no de outro.
 - Cada linha da seção tem Banco/Cartão, Forma de Pagamento (ambos com a opção "Outro" para texto
 livre, igual aos demais campos do formulário) e Valor daquela parte específica.
 - Um indicador mostra o total já informado e avisa em vermelho quando a soma ainda não bate com
 o Valor total do lançamento — a gravação só é permitida quando os dois valores coincidem.
 - Quando o pagamento é dividido, os campos únicos de Banco/Cartão e Forma de Pagamento do topo
 do formulário ficam de fora (o pagamento real vive nas linhas da seção); no caso comum
 (pagamento único, como sempre foi) nada muda.
 - Lançamentos com pagamento dividido são reconhecidos automaticamente pelo Leitor de Notas com
 IA quando o documento mostrar 2 ou mais formas/valores de pagamento distintos — de forma
 independente de o documento também ter múltiplos itens/produtos (uma nota pode ter as duas
 coisas ao mesmo tempo, só uma delas, ou nenhuma).
 - Saldo de conta corrente e limite de cartão de crédito (aba Saldos) passam a contar corretamente
 apenas a fatia de cada lançamento dividido que pertence a cada conta.
 - Filtro por Banco/Cartão e por Forma de Pagamento (aba Lançamentos) também encontram
 lançamentos com pagamento dividido, considerando qualquer uma das partes.
 - Exportação e Importação em XLSX ganharam sub-linhas "Pagamento N" (no mesmo padrão das
 sub-linhas "Item N" já existentes para múltiplos itens), preservando os dados na ida e volta
 pela planilha sem gerar duplicatas.
 - Renomear uma opção de Banco/Cartão ou Forma de Pagamento (aba Configurações → Gerenciar
 Listas) agora propaga corretamente também para os pagamentos divididos já salvos.
 - Nova tabela no banco de dados: `financeiro_pagamentos_lancamento` (mesmo padrão de
 `financeiro_itens_lancamento`, mas para as partes do pagamento em vez dos produtos).

## v1.13.0 — 06/08/2026

- **Atalho de teclado para limpar filtros**: `Alt+L` limpa todos os campos da aba Filtros e volta
 a exibir todos os lançamentos, de qualquer lugar da tela — sem precisar estar na aba Filtros
 nem clicar no botão "Limpar Filtros".
 - Assim como os demais atalhos de ação (`Alt+S`, `Alt+P`, `Alt+E`, `Alt+X`), funciona em
 qualquer aba e **não muda a aba atual** — você continua exatamente onde estava.
 - Botão "Limpar Filtros" também ganhou um rótulo indicando o atalho, para quem usa leitor de tela.
 - O texto explicativo sobre os atalhos das linhas, que antes ficava sempre visível acima da
 tabela de Lançamentos e era lido pelo NVDA repetidamente ao navegar por cada linha, foi
 removido — os atalhos continuam funcionando normalmente, só não há mais essa explicação
 repetida na tela nem no discurso do leitor de tela.
- **Reorganização das colunas Status/Detalhes da tabela de Lançamentos**: a coluna que antes se
 chamava "Pago" (com a caixa de marcação) agora se chama **Status**, já que é literalmente ali
 que o status pago/pendente do lançamento é definido e exibido.
 - A antiga coluna "Status" (que misturava selo de pago/pendente, número de itens e número da
 parcela) foi renomeada para **Detalhes** e agora mostra só o que faz sentido nela: o selo de
 quantidade de itens (para lançamentos múltiplos) e o ícone de documento vinculado, quando houver.
 - O número da parcela (ex.: 3/12) saiu dessa coluna — ele já aparece, sem duplicação, na coluna
 **Parcelamento**.
 - O selo textual "✓ Pago" / "⏳ Pendente" que ficava nessa coluna também saiu, por ser redundante
 com a nova coluna Status — a informação de pago/pendente continua acessível pela caixa de
 marcação, pela cor da linha e pela leitura de tela.
- **Ícone azul para "Entrada (receita)"**: como não existe emoji de triângulo azul no padrão
 Unicode, o botão "Entrada (receita)" (no formulário de Novo Lançamento e no Parcelamento
 Automático) passou a usar um triângulo desenhado em CSS, na cor de destaque azul do app, no
 lugar do antigo 🔺 (que renderizava vermelho em praticamente todo dispositivo, confundindo com
 o botão de Saída). O botão de Saída continua com o triângulo vermelho para baixo (🔻).
- **Placeholder do campo Valor simplificado**: o campo onde se digita o valor do lançamento (e o
 do Parcelamento Automático) agora mostra só a dica "Valor", em vez de um número de exemplo como
 "Ex.: 150,00".

## v1.12.0 — 05/08/2026

- **Marcar como pago já no formulário**: o formulário de Novo Lançamento agora tem uma caixa de
 verificação **"Marcar como pago"**, logo antes do botão Salvar. Deixe desmarcada para criar o
 lançamento como **Pendente** (padrão) ou marque para já criá-lo como **Pago**, sem precisar ir
 até a tabela depois.
 - Ao editar um lançamento existente, a caixa já vem preenchida com o status atual dele, e
 qualquer mudança nela é salva junto com o restante da edição.

## v1.11.0 — 05/08/2026

- **Vínculo entre Documento e Lançamento**: ao analisar um documento com a IA (novo ou já guardado
 na aba Documentos) e salvar o lançamento resultante, o documento agora é automaticamente
 **vinculado** a esse lançamento — não é mais preciso lembrar qual comprovante deu origem a qual
 registro.
 - Enquanto o formulário está preenchido a partir de um documento, aparece um aviso "📎 Documento
 será vinculado a este lançamento ao salvar", com um botão **Não vincular** para cancelar o
 vínculo antes de salvar, se preferir.
 - Na aba **Documentos**, nova coluna **Lançamento** mostra a qual lançamento (data e valor) cada
 documento está vinculado, com um botão **🔗** que leva direto até a linha correspondente na
 tabela de Lançamentos (trocando de página automaticamente, se for o caso), e um link
 **Desvincular** para remover a associação sem excluir o documento.
 - Na tabela de **Lançamentos**, um selo **📎** aparece nos lançamentos com documento vinculado,
 com um botão de ação que leva direto até a aba Documentos e localiza o arquivo correspondente.
 - Texto colado (sem arquivo) e documentos guardados sem passar pela IA não geram vínculo
 automático — o vínculo só é criado quando o documento realmente foi a origem dos dados do
 lançamento salvo.
 - Se o documento vinculado for excluído, o vínculo é removido automaticamente do lançamento (o
 lançamento em si não é afetado).
 - Requer a migração SQL `2026-08-05_vinculo_documento_lancamento.sql` (nova coluna
 `lancamento_id` na tabela `financeiro_documentos_armazenados`).

## v1.10.0 — 02/08/2026

- **Mais telas em formato de tabela**: além da aba Documentos, agora também estão em formato de
 tabela: **Gerenciar Listas** (Banco/Cartão, Categoria, Credor, Devedor, Forma de Pagamento,
 Estabelecimento), **Correções Aprendidas (IA)** e **Contas e Cartões** (aba Saldos) — mesmo
 padrão visual e de acessibilidade já usado na tabela de Lançamentos.
- **Botão Editar em cada linha**: todas essas tabelas — Documentos, Gerenciar Listas, Correções
 Aprendidas e Contas e Cartões — agora têm um botão **✏️ Editar** ao lado do **🗑️ Excluir** em
 cada linha:
 - Em **Gerenciar Listas**, Editar abre uma janela para renomear a opção; o novo nome é
 propagado automaticamente para todos os lançamentos (e itens, no caso de Categoria) que já
 usavam o valor antigo, para nada ficar "órfão".
 - Em **Correções Aprendidas**, Editar abre uma janela para ajustar o valor errado, o valor
 correto e o contexto da correção, sem precisar excluir e recriar do zero.
 - Em **Contas e Cartões** (aba Saldos), Editar abre uma janela dedicada onde agora ficam o
 seletor de Tipo (Conta Corrente / Cartão de Crédito) e o campo de Saldo Inicial ou Limite
 Total — antes esses campos ficavam sempre visíveis ao lado de cada banco; agora só aparecem
 ao clicar em Editar. A tabela em si mostra apenas Banco/Cartão, Tipo e a Situação Atual
 calculada (o Saldo Inicial/Limite configurado não fica mais como coluna da tabela, só dentro
 da janela de edição), com um botão **Excluir** para remover a configuração (o Banco/Cartão
 em si continua existindo na lista de opções) e o botão **🔍 Ver Lançamentos** para auditoria,
 como antes.

## v1.9.0 — 26/07/2026

- **Opção "Outro" movida para o final das listas**: em todos os campos de lista (Banco/Cartão,
 Estabelecimento, Forma de Pagamento, Categoria, Credor, Devedor, e a Categoria de cada item em
 Itens Múltiplos), a opção **"✏️ Outro (digitar uma vez)"** agora aparece por último, depois de
 todas as opções já cadastradas — antes ficava no topo, à frente delas.
- **Botão de remover opção retirado do formulário de preenchimento**: os botões "−" ao lado de
 cada campo de lista, no formulário de Novo Lançamento, foram removidos. Remover uma opção agora
 só é possível pelo painel **Gerenciar Listas**, na aba Configurações — evita remoções
 acidentais durante o preenchimento do dia a dia. O botão "+" (adicionar) continua no formulário
 normalmente.
- **Campo "Parcela" removido do formulário**: como o parcelamento manual não tinha mais utilidade
 depois da chegada do **Parcelamento Automático** (que já cuida disso com sua função própria) —
 e a lista de opções de parcela vinha crescendo indefinidamente a cada parcelamento feito, sem
 necessidade — o campo de lista "Parcela" foi retirado do formulário de Novo Lançamento e da aba
 Gerenciar Listas. A etiqueta de parcela (ex.: "3/12") continua sendo gravada automaticamente
 pelo Parcelamento Automático e preservada normalmente ao editar um lançamento parcelado.
- **Coluna "Parcelamento" na tabela e na exportação XLSX**: em vez de aparecer em branco ou com
 "—" quando o lançamento não é parcelado, agora mostra **"À vista"**. Lançamentos parcelados
 continuam mostrando a etiqueta normal (ex.: "3/12"). A importação de planilha reconhece "À
 vista" automaticamente como "sem parcela", então reimportar um backup exportado não cria
 duplicatas por causa desse texto.
- **Correção**: os campos do Parcelamento Automático (Banco/Cartão, Estabelecimento, Forma de
 Pagamento, Categoria, Credor, Devedor) agora respeitam corretamente a opção "Outro" quando
 selecionada no formulário principal antes de parcelar — antes, o parcelamento ignorava o texto
 avulso digitado.

## v1.8.0 — 26/07/2026

- **Opção "Outro (digitar uma vez)" nas caixas combinadas**: os 7 campos de lista do formulário
 de Novo Lançamento (Banco/Cartão, Estabelecimento, Forma de Pagamento, Parcela, Categoria,
 Credor, Devedor) — e também a Categoria de cada item, nos lançamentos com Itens Múltiplos —
 agora têm uma opção fixa no topo da lista: **"✏️ Outro (digitar uma vez)"**. Ao escolhê-la, um
 campo de texto aparece ao lado para digitar um valor avulso, que é usado normalmente no
 lançamento mas **nunca é gravado** nas listas permanentes (Gerenciar Listas). Serve para valores
 que você só vai usar uma única vez e não vale a pena cadastrar (ex.: um estabelecimento
 visitado uma vez só, ou uma observação pontual de banco/categoria).
 - O leitor de tela anuncia automaticamente quando o campo de texto aparece, e o foco vai
 direto para ele.
 - Se você salvar (ou tentar salvar) sem digitar nada no campo "Outro", o app avisa e mantém o
 foco ali, sem deixar o lançamento ir para a nuvem com um campo vazio.
 - Ao editar um lançamento que tenha algum desses campos preenchido com um valor que não existe
 (mais) nas listas cadastradas — seja porque foi salvo como texto avulso, seja porque a opção
 foi removida depois — o formulário agora reconhece isso automaticamente e volta a mostrar o
 texto original no modo "Outro", em vez de aparecer em branco.

## v1.7.0 — 24/07/2026

- **Leitor de Notas com IA — itens múltiplos automáticos**: quando o documento enviado (nota
 fiscal, recibo etc.) listar 2 ou mais produtos/serviços com valores individuais, o app agora
 preenche automaticamente a seção "Itens do Lançamento" com um item para cada um, já com valor,
 categoria (quando reconhecida entre as já cadastradas) e descrição. Documentos com apenas 1
 item ou comprovantes de pagamento único (Pix, transferência, boleto) continuam preenchendo o
 lançamento como simples, sem usar a seção de Itens — como sempre foi.
- **Leitor de Notas com IA — Data Vencimento**: quando o documento for um boleto ou fatura com
 data de vencimento explícita, esse campo também é preenchido automaticamente (antes só a Data
 Origem era preenchida pela IA).
- **Nova função: Memória de Correções da IA** — mesmo recurso já validado no Banca Pro, adaptado
 ao Controle Financeiro. Sempre que você corrige, antes de salvar, um valor de Banco/Cartão,
 Estabelecimento, Forma de Pagamento, Categoria, Credor ou Devedor que o Leitor de Notas sugeriu,
 o app memoriza essa correção automaticamente. Nas próximas leituras, essas preferências já
 confirmadas são enviadas para a IA priorizar em vez de repetir o mesmo erro de inferência. Nova
 seção "🧠 Correções Aprendidas (IA)" na aba Configurações, com a lista de correções memorizadas
 e um botão para apagar tudo, se quiser que a IA volte a inferir do zero.
 **Requer rodar a migração SQL `migracao_correcoes_ia.sql` uma única vez no Supabase** (cria a
 tabela `correcoes_ia`, com RLS por usuário) — sem isso, o recurso fica desativado
 silenciosamente (o resto do app continua funcionando normalmente).

## v1.6.0 — 18/07/2026

- **Seleção de linha na tabela de Lançamentos**: cada linha agora pode ser selecionada — clique
 nela, ou navegue até ela pelo teclado (Tab, ou o modo de navegação por tabela do NVDA,
 Ctrl+Alt+Setas) e pressione Enter para dar foco real a ela. Isso habilita quatro novos atalhos
 de teclado:
 - **Alt+P** — marca/desmarca a linha selecionada como Pago (equivale a clicar na caixinha).
 - **Alt+E** — edita a linha selecionada (leva até a aba Novo Lançamento já preenchida).
 - **Alt+X** — exclui a linha selecionada (pede confirmação, como o botão 🗑).
 - **Alt+S** — salva o formulário de Novo Lançamento a qualquer momento, mesmo estando em outra
 aba.
 Uma dica com essas quatro combinações aparece acima da tabela, na aba Lançamentos.
- A caixinha "Pago" e os botões "✏️ Editar"/"🗑 Excluir" de cada linha continuam funcionando
 normalmente por clique; o que mudou é que agora não fazem mais parte da navegação por Tab
 isolada — a linha inteira é o ponto de parada do Tab, e as ações ficam nos atalhos acima.

## v1.5.2 — 17/07/2026

- **Ordem das abas alterada**: "Novo Lançamento" agora é a 1ª aba (e a que abre por padrão ao
 entrar no app) e "Lançamentos" (a tabela) passou a ser a 2ª. As demais abas mantêm a mesma
 posição. Os atalhos de teclado foram remapeados de acordo: **Alt+1** agora abre Novo Lançamento
 e **Alt+2** abre Lançamentos.
- Guia de Uso atualizado para refletir a nova ordem e os atalhos corretos.

## v1.5.1 — 17/07/2026

- **Mudança no cálculo do limite de Cartão de Crédito**: agora o app usa **só o campo
 Banco/Cartão** — não exige mais que a Categoria seja "Cartão de Crédito". Isso libera a
 Categoria pra descrever o gasto de verdade (Alimentação, Transporte, etc.) em compras no
 cartão, sem prejudicar o cálculo do limite. Continua contando lançamentos Pago e Pendente
 (compra parcelada e fatura em aberto consomem limite mesmo antes de "Pago").
- Guia de Uso (Saldos → Contas e Cartões) atualizado para refletir essa mudança e a correção da
 v1.5.0 (saldo de conta corrente só considera lançamentos Pago).

## v1.5.0 — 17/07/2026

- **Correção no saldo de Conta Corrente**: o cálculo agora considera **apenas os lançamentos
 marcados como Pago**. Lançamentos Pendentes são coisas agendadas/previstas que ainda não
 aconteceram de verdade na conta, então não devem mais afetar o "Saldo atual" exibido em Saldos.
 (O limite de Cartão de Crédito **não** mudou nesse ponto — pendentes continuam contando, porque
 normalmente representam compra já feita com fatura em aberto.)
- **Correção no limite de Cartão de Crédito**: a comparação que identifica lançamentos como
 "Cartão de Crédito" (usada para calcular o limite consumido) agora ignora diferenças de acento,
 maiúscula/minúscula e espaços extras — a mesma técnica de comparação tolerante já usada pelo
 Leitor de Notas por IA. Antes, qualquer diferença sutil no texto da Categoria (por exemplo, um
 acento digitado de forma diferente) fazia a comparação falhar silenciosamente, e o limite nunca
 mudava, não importava o que fosse lançado.

## v1.4.2 — 17/07/2026

- **Correção em Saldos**: os botões "Salvar" e "🔍 Ver Lançamentos" de cada conta/cartão podiam,
 em casos raros, operar sobre um nome de banco montado de forma diferente do valor realmente
 cadastrado — o nome era remontado dentro do próprio comando de clique, um caminho separado e
 mais frágil do que o usado no resto da tela. Isso já tinha sido corrigido numa versão anterior,
 mas a correção não tinha chegado a esta base (que seguiu de um ponto anterior do
 desenvolvimento). Ambos os botões agora sempre leem o nome do banco/cartão do mesmo lugar usado
 para exibi-lo na tela, eliminando esse tipo de descompasso.

## v1.4.1 — 15/07/2026

- **Correção de acessibilidade**: os três botões de seleção de arquivo (Leitor de Notas IA,
 Guardar Novo Arquivo e Importar XLSX) geravam **dois pontos de foco** para uma única ação —
 o botão estilizado e, logo em seguida, o `\<input type="file"\>` real (que o NVDA anunciava
 como "...Nenhum arquivo escolhido"). O input real agora fica fora da navegação por Tab e fora
 da árvore de acessibilidade (`tabindex="-1"` + `aria-hidden="true"`); o botão continua
 funcionando normalmente (clique e Enter/Espaço), só que sem duplicar o anúncio no leitor de
 tela.

## v1.4.0 — 15/07/2026

- **Novas abas dedicadas**: o formulário "Novo Lançamento" (com o Leitor de Notas por IA) e os
 "Filtros" saíram da aba Lançamentos e ganharam abas próprias. A aba Lançamentos agora mostra só
 a tabela. Atalhos de teclado atualizados para **Alt+1** a **Alt+6** (Lançamentos, Novo
 Lançamento, Filtros, Saldos, Documentos, Configurações). O botão "🔍 Ver Lançamentos" (aba
 Saldos) e o botão "✏️ Editar" (na tabela) agora levam automaticamente até a aba certa.
- **Leitor de Notas com IA — banco Next**: comprovantes do banco Next (que costumam vir com o
 nome do parceiro emissor junto, ex.: "Next Bradesco", "Next 237 Bradesco S.A.") agora marcam
 direto a opção "Next" já cadastrada no campo Banco/Cartão, em vez de sugerir uma opção nova.
- **Leitor de Notas com IA — nomes de Credor/Devedor**: nomes que vêm em CAIXA ALTA ou com
 acentuação diferente da cadastrada (ex.: "FABIO SCHEFFER MORAES" no comprovante vs. "Fábio
 Scheffer Moraes" já cadastrado) agora são reconhecidos como a mesma pessoa e a opção já
 cadastrada é selecionada automaticamente.

## v1.3.0 — 14/07/2026

- **Paginação na tabela de Lançamentos**: a lista agora é dividida em páginas em vez de carregar
 tudo de uma vez. Barra de navegação abaixo da tabela com botões Primeira, Anterior, Próxima e
 Última página, e indicação de "X–Y de Z registros".
- Nova opção **"Itens por página"** na aba Configurações (seção "Exibição"), com escolha entre
 10, 25, 50, 100, 200 ou "Mostrar todos (sem paginação)". A preferência fica salva no navegador.
- Aba **Saldos**: novo botão **"🔍 Ver Lançamentos"** em cada conta/cartão configurado — filtra a
 aba Lançamentos exatamente pelo mesmo conjunto de registros usado no cálculo do saldo/limite
 daquela conta, para conferir data por data se o valor calculado bate com a realidade.

## v1.2.0 — 12/07/2026

- Atalhos de teclado **Alt+1** a **Alt+4** para pular direto para qualquer aba (Lançamentos,
 Saldos, Documentos, Configurações) de qualquer lugar da tela, sem precisar navegar até a barra
 de abas primeiro. O foco vai para a aba escolhida e o leitor de tela anuncia a troca.
- Nova página `changelog.html`, com o mesmo estilo visual do guia de uso, mostrando o histórico de
 versões de forma organizada (sem precisar abrir o `CHANGELOG.md` bruto).
- Link para o changelog adicionado ao lado do link "Ajuda" no cabeçalho do app, na tela de login
 (ao lado do link do guia de uso), e no cabeçalho do próprio guia de uso — os três se
 interligam.

## v1.1.0 — 10/07/2026

- Aba Documentos: além de buscar por nome do arquivo, agora dá pra filtrar por período (data em
 que o documento foi guardado, de/até). Útil quando o nome do arquivo é genérico demais (ex.:
 "comprovante.pdf") e não ajuda a diferenciar.
- Botão "Limpar Filtro" para voltar a ver todos os documentos de uma vez.
- Wiki atualizado: nova seção "Documentos" cobrindo guardar/analisar/baixar/excluir/buscar, e
 correções na Visão Geral e na aba Saldos (o app agora tem 4 abas, não 3, e o Resumo em Tempo
 Real ficou sempre visível no topo em vez de exclusivo da aba Saldos).

## v1.0.0 — 10/07/2026

Primeira versão com número de versão rastreado. Este marco reúne tudo que já estava em produção
até esta data:

### Leitor de Notas e Comprovantes (IA)
- Leitura automática de notas fiscais e comprovantes via IA, com pré-preenchimento do formulário de
 lançamento (data, valor, banco, categoria, forma de pagamento, credor, devedor, descrição).
- Suporte a imagem, PDF, TXT, XML e XLSX, além de texto colado diretamente (sem precisar de arquivo).
- Estratégia de provedor: tenta Google Gemini primeiro (gratuito) e usa Anthropic Claude como fallback
 automático se o Gemini falhar.
- Sugestões da IA que não batem com opções já cadastradas (banco, categoria etc.) aparecem com botão
 de adicionar rápido.

### Lançamentos
- Campo de valor com seletor "Entrada / Saída" — não é mais preciso digitar sinal negativo; o sinal é
 aplicado automaticamente conforme o tipo escolhido, tanto em lançamentos simples quanto com itens.
- Lançamentos com múltiplos itens: cada item pode ter valor negativo para representar desconto,
 descontado do total antes de aplicar o sinal geral do lançamento.
- Parcelamento com o mesmo seletor Entrada/Saída, herdando o tipo do lançamento principal.
- Descrição em campo multilinhas.

### Contas e Cartões
- Configuração de cada Banco/Cartão como Conta Corrente (com saldo inicial) ou Cartão de Crédito
 (com limite total).
- Saldo de conta corrente e limite de cartão calculados automaticamente a partir dos lançamentos
 (Categoria "Cartão de Crédito" + Entrada/Saída definem o consumo e a quitação de fatura).

### Documentos Armazenados
- Upload de notas/comprovantes para um bucket privado no Supabase Storage, com metadados numa tabela
 própria (nome, tamanho, data).
- Cada usuário só acessa os próprios arquivos (RLS por pasta).
- Ações por documento: analisar com IA, baixar o arquivo original, ou excluir.
- Busca por nome de arquivo.

### Navegação e organização
- App reorganizado em abas: Lançamentos, Saldos, Documentos e Configurações — funciona igual em
 desktop e celular, com navegação por teclado (setas, Home/End) e anúncios para leitor de tela.
- Resumo em Tempo Real (saldo total, pago, pendente, contagem) sempre visível no topo, em qualquer aba.
- Aba Configurações reúne exportar/importar XLSX, remover duplicatas, e gerenciamento das listas
 (Banco, Categoria, Credor, Devedor, Forma de Pagamento, Parcela, Estabelecimento).

### Infraestrutura
- Migrado de Netlify para Cloudflare Workers (arquivos estáticos + rota `/api/ler-documento`).
- Chaves de API (Gemini, Anthropic) nunca ficam no navegador — vivem só como variáveis de ambiente
 no Cloudflare.

---

## Como usar este changelog daqui pra frente

A cada mudança relevante entregue, um novo bloco de versão é adicionado no topo deste arquivo,
seguindo o padrão:

```
## vX.Y.Z — DD/MM/AAAA
- O que mudou, em linguagem direta.
```

- **X (major)**: mudança estrutural grande ou que quebra algo do funcionamento anterior.
- **Y (minor)**: novo recurso.
- **Z (patch)**: correção de bug ou ajuste pequeno.

O rodapé do app (`index.html`) é atualizado junto, na mesma entrega, para sempre bater com este arquivo.
