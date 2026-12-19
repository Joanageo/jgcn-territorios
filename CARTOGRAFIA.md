# Cartografia nacional · JGCN Territórios

Abra [o mapa](webgis/index.html) no navegador. Os arquivos do diretório webgis precisam ficar juntos. O mapa funciona sem servidor e sem acesso ao PostGIS pelo navegador. Esta edição é uma prévia local. A página Previa-indigena.html continua disponível para as listas de etnias e línguas.

## Exercício em Pernambuco

1. Em Povos indígenas, escolha Pernambuco. Na faixa de 5 anos ou mais, 3.780 de 98.197 pessoas indígenas declararam usar língua indígena no domicílio. O cálculo 100 × 3.780 / 98.197 resulta em 3,85% após arredondamento. A cor mostra a primeira faixa, até 5%.
2. Troque para Localidades indígenas. O painel mostra 416 códigos distintos. Clique em Explorar municípios para visualizar a distribuição desses códigos. O recorte inclui Fernando de Noronha. Use o botão + para aproximar o continente.
3. Selecione Comunidades quilombolas. Compare 621 localidades com 566 comunidades declaradas. Uma comunidade pode ter mais de uma localidade. Nenhuma das medidas representa área titulada.
4. Em Terras indígenas, escolha Reserva Indígena e Regularizada. Pernambuco tem três códigos nessa combinação. Selecione Brasil mantendo os filtros para obter 40. Visão inicial limpa os filtros.

## Como o código funciona

### SQL

[05_webgis.sql](sql/05_webgis.sql) consulta painel_uf, cria duas visões temporárias na sessão e grava CSV. GROUP BY municipio reduz várias linhas a uma linha por município. COUNT(DISTINCT comunidade) conta o código uma única vez. LEFT JOIN mantém municípios sem registros, com valor nulo. Agregar antes de juntar evita multiplicar contagens. UNION ALL mantém totais nacionais de terras separados dos vínculos estaduais, pois uma terra pode abranger mais de uma UF.

### Python

[exportar_mapa.py](exportar_mapa.py) lê a malha em GeoJSON, formato que combina geometria e atributos. O campo codarea corresponde ao código do IBGE. Ligamos cada polígono à linha estatística de mesmo código e conferimos as somas municipais por UF. O arquivo webgis/dados.js permite abrir a página por duplo clique. A exportação leva limites administrativos e indicadores agregados. Não leva pontos individuais, polígonos de terras, credenciais ou conexão ao banco.

Malhas de 2022 da API do IBGE em coordenadas geográficas, lidas como EPSG:4326. Resolução intermediária para UF e mínima para municípios. A versão de tela usa make_valid em 41 e 1303007, preservando partes poligonais. Os arquivos originais não foram editados. O cadastro de nomes de 2025 traz três códigos fora da malha de 2022, sem valores para os três indicadores municipais. [Conferência, URLs e assinaturas](derivados/web/conferencia.json). Não usar limites simplificados para calcular áreas ou definir pertencimento. Dados de localidades seguem vínculos administrativos, sem usar coordenadas pontuais em revisão.

### JavaScript e Leaflet

[mapa.js](webgis/mapa.js) guarda os indicadores em info e as paletas em cores. Cada lista de quatro limites produz cinco classes. Para 28,51%, dois limites são menores que o valor (5 e 15), portanto a posição 2 da paleta, contada a partir de zero, define a terceira cor. Como o teste usa maior estrito, 15% ainda pertence à segunda classe. Cinza é reservado para ausência de registro ou de combinação de filtros.

render lê os menus, escolhe os polígonos, calcula os valores e aplica o estilo em L.geoJSON. O evento de clique atualiza o mesmo seletor usado pelo teclado. O mapa municipal usa cortes próprios, fixos entre estados. Ao pedir detalhamento de um indicador exclusivo das UFs, o menu passa para localidades indígenas. Os totais absolutos dependem do tamanho e distribuição das populações. Não interpretar cor escura como risco, densidade ou vulnerabilidade. As faixas são escolhas editoriais, sem status de classificação oficial.

## Manutenção

Para atualizar a exportação com as mesmas versões já auditadas, com o GeoLab ativo execute .\exportar_mapa.ps1 na pasta jgcn-territorios. Para novas edições, revise os totais nacionais, as datas e os testes. O teste teste_mapa.cjs usa Playwright e Chrome. Ele verifica menus, resultados conhecidos e largura da página para celular. Antes da publicação, revisar o risco de identificação em contagens municipais pequenas e as condições de redistribuição. Fontes adicionais no [guia de dados](INDIGENAS.md).
## Sobrepor limites territoriais

Abra [o mapa](webgis/index.html). Acima da cartografia, marque uma ou mais caixas. A cor do preenchimento de fundo traduz o indicador. Os contornos são outra informação, independente do cálculo estatístico.

| Controle | Fonte, data e cobertura | Desenho |
|---|---|---|
| Terras indígenas | Funai, tis_poligonais, 16/12/2026, 668 códigos | Índigo contínuo |
| Unidades de conservação | MMA, CNUC de 31/07/2026, 3.406 polígonos ativos, inclusive marinhos | Verde contínuo |
| Territórios quilombolas | IBGE, Quadro Geográfico 2022, recorte 620 versão 02, 495 códigos | Magenta tracejado |

O painel de camadas informa totais nacionais. Selecionar uma UF muda o indicador lateral, sem recortar as geometrias. Para examinar Pernambuco de perto, selecione a UF e explore os municípios. Os limites podem continuar fora do recorte. A aba Terras indígenas permite filtrar a camada TI por modalidade e fase. As caixas continuam independentes ao mudar de tema. Ao sair da aba de terras, os filtros de TI deixam de atuar.

### Exercício

1. Marque apenas Terras indígenas. Abra a aba Terras indígenas e selecione Reserva Indígena e Regularizada. Confira 40 registros nacionais.
2. Adicione Unidades de conservação. Aproxime com + e reduza a opacidade para comparar os contornos com as cores do indicador.
3. Adicione Territórios quilombolas e desmarque as outras duas caixas. A camada quilombola continua ativa. Passe o cursor ou toque no polígono e leia a identificação abaixo do mapa. Use Ocultar todas para limpar apenas os limites. Visão inicial também redefine filtros e opacidade.

### Como ler o código

Em [index.html](webgis/index.html), input type="checkbox" cria uma caixa de seleção. O atributo id identifica cada camada. Em [camadas.js](webgis/camadas.js), o evento change chama atualizarCamadas. A propriedade checked informa se a caixa está marcada. O método filter seleciona feições por fase e modalidade quando aplicável. L.geoJSON interpreta as geometrias e addTo(map) insere o conjunto no mapa. O objeto grupos guarda cada conjunto pelo seu id. map.removeLayer retira do mapa apenas o conjunto escolhido.

Cada pane é um plano de desenho. zIndex ordena UC, TI e TQ acima da cor de fundo. pointerEvents mantém a seleção dos municípios através dos contornos. O controle de opacidade altera os planos de referência sem desbotar o mapa estatístico. A identificação por cursor testa os anéis simplificados e pode ser imprecisa na borda.

### Atualização e limites de uso

Execute python exportar_limites.py na pasta jgcn-territorios para reconstruir webgis/limites.js separadamente dos indicadores. O script utiliza a cópia Funai de originais, o arquivo compartilhado bases-juruena/uc.zip e o [WFS oficial do IBGE](https://geoservicos.ibge.gov.br/geoserver/CGMAT/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=CGMAT:qg_2022_620_territorioquilombola__v02&outputFormat=application/json&srsName=EPSG:4326). O [registro da exportação](derivados/web/camadas.json) contém identificadores SHA-256. A seleção do CNUC exclui a camada pontual. As fontes em EPSG:4674 e 4326 foram convertidas para EPSG:4326 e simplificadas com tolerância de 0,003 grau para tela. Uma UC manteve a geometria original após falha de validade na generalização. Nenhuma geometria final vazia ou inválida. Para evitar confusão, não interpretar o contorno como limite cadastral.

O IBGE traz 147 códigos com status TITULADO e outros 348 em diferentes condições na edição de 2022. As 495 feições não representam todas as comunidades, nem a situação jurídica atual. A comparação visual não calcula interseções ou áreas. Use as fontes originais, datas compatíveis e projeção adequada para análise quantitativa.
## Busca por etnia ou língua · Aula prática

Abra [a busca](webgis/index.html#busca). Escolha Etnia, digite Xukuru e clique em Pernambuco no gráfico. Em seguida escolha Língua e digite yathe. A UF permanece selecionada. Para ver o total, selecione Brasil. As opções ficam no menu Resultados, inclusive quando o fragmento digitado corresponde a mais de uma categoria.

### 1. Preparar os números

No [SQL](sql/05_webgis.sql), JOIN liga o código da categoria ao seu nome. UNION ALL empilha as duas consultas, mantendo a coluna grupo para diferenciar uma língua de uma etnia com o mesmo nome. GROUP BY agrupa as UFs por categoria. A origem é o Censo 2022, tabelas complementares 25 e 26. O recorte de línguas considera o uso no domicílio por pessoas indígenas de 2 anos ou mais. As declarações não identificam local de origem, domínio territorial ou correspondência entre etnia e língua.

SUM calcula o total nacional da categoria. FILTER dentro de json_object_agg envia ao gráfico apenas as UFs com 20 declarações ou mais. Aplicar esse filtro com WHERE antes de SUM reduziria incorretamente o denominador. Totais nacionais inferiores a 20 também ficam ocultos. Este corte é uma escolha de apresentação local. Não garante sigilo estatístico. O [exportador](exportar_mapa.py) verifica os 686 códigos por grupo e grava catalogo.js. Para atualizar com o banco ativo, execute .\exportar_mapa.ps1 na pasta do projeto.

### 2. Ligar os controles ao mapa

Em [busca.js](webgis/busca.js), normalizar remove acentos e diferenças de caixa apenas para comparar nomes. filter restringe o catálogo ao tipo escolhido e includes busca um trecho do nome. A opção selecionada guarda o código. O evento input responde à digitação, enquanto change reage aos seletores. Ambos chamam render em [mapa.js](webgis/mapa.js). Para cada polígono, a sigla da UF procura a contagem correspondente. Sem valor exibível, o polígono fica cinza.

### 3. Construir as barras

A função mostrarDistribuicao usa sort para ordenar as UFs da maior para a menor contagem. A largura de cada barra é 100 × declarações estaduais / declarações nacionais da categoria, com escala fixa de 0 a 100. O botão da barra chama a mesma função de seleção do polígono. A escolha do indicador muda a cor do mapa e o valor do cartão. As barras mostram simultaneamente quantidade e participação. Role a lista para ver as demais UFs.

Exemplo de Yathê em Pernambuco: 2.946 ÷ 3.250 × 100 = 90,65%. O denominador é o total de declarações de Yathê no Brasil. As UFs com valores ocultos seguem no denominador. Não some as categorias para contar pessoas, pois o Censo admitiu múltiplas declarações. Para comparar com o uso de qualquer língua pela população indígena residente, consulte a aba Povos indígenas e selecione a faixa etária adequada.
