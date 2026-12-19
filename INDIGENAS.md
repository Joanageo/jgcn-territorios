# JGCN Territórios · Povos indígenas

[Abrir a prévia local](Previa-indigena.html) · [Indicadores por UF](derivados/diversidade/indicadores.csv) · [Fontes e assinaturas](derivados/diversidade/fontes.csv)

## Como ler os números

1. O Censo 2022 mede pessoas por residência. Nas tabelas complementares 12 e 13 do [IBGE](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Etnias_e_Linguas_Indigenas_principais_caracteristicas_sociodemograficas_Resultados_do_universo/), separamos a população total, as pessoas com 2 anos ou mais e aquelas com 5 anos ou mais. Cada percentual usa a população indígena da própria faixa etária como denominador. As 27 UFs reproduzem os totais nacionais. Em cada faixa, respostas afirmativas e negativas somam a base.
2. As selecionadas 3 e 7 informam a diversidade de etnias e de línguas (5 anos ou mais) em cada UF. O Brasil vem da linha nacional. O mesmo povo pode estar em vários estados. As colunas de 2010 servem de referência e a comparação exige consultar as mudanças metodológicas e os tradutores dos apêndices 7 e 8.
3. Nas complementares 25 e 26, agregamos municípios por UF e código de categoria. Separamos respostas ausentes, indefinidas, não especificadas e outras categorias das Américas conforme as notas das selecionadas. As [etnias](derivados/diversidade/etnias_uf.csv) reproduzem os 391 códigos nacionais e os 27 totais estaduais. As [línguas](derivados/diversidade/linguas2_uf.csv) referem-se a 2 anos ou mais. A base de 5 anos ou mais é outra. Em Pernambuco, a C26 dá 2.946 declarações de Yathê a partir dos 2 anos e a C23 registra 2.828 a partir dos 5 anos. Até duas etnias e três línguas podiam ser declaradas. Nunca somar as categorias para estimar pessoas únicas.
4. A prévia mostra apenas categorias com 20 declarações ou mais no recorte escolhido. Este filtro editorial local não é regra do IBGE nem garantia de anonimização. Os cartões usam totais oficiais sem o filtro. Não associar nomes de povos diretamente a línguas ou polígonos. Não publicar os arquivos de trabalho sem revisão de sensibilidade.
5. A [Funai](https://www.gov.br/funai/pt-br/atuacao/terras-indigenas/geoprocessamento-e-mapas) fornece a situação da terra. A [matriz](derivados/diversidade/modalidades.csv) separa modalidade de fase e o [resumo estadual](derivados/diversidade/fases_uf.csv) conta códigos distintos por UF. Na extração de 16/12/2026, 19 terras citam várias UFs. Os oito polígonos em estudo têm modalidade Interditada. A camada não esgota as áreas em estudo. Registros ausentes não significam população ausente.

## Compatibilidade entre datas

A nota 6 da selecionada 6 fixa 31/07/2022 para o recorte censitário de terras declaradas, homologadas, regularizadas ou encaminhadas como reservas. A C17 apresenta 573 códigos nacionais e a C18 tem 602 linhas de terras por UF para os mesmos 573 códigos. A coluna Etnia da C17 está vazia. Mantivemos X e traços nos originais sem convertê-los em zero.

Na [conferência por código](derivados/diversidade/conferencia_ti.csv), 572 códigos coincidem com os polígonos da Funai, 96 aparecem só na camada de 2026 e um só na C17. Rio Gregório aparece como 39401 na C17 e 39402 na Funai. Verificar atos e histórico de limites antes de vincular. Código igual não prova estabilidade geométrica. A diferença de cobertura não mede criação de novas terras.

## Reproduzir

Na pasta do projeto, execute python obter_diversidade.py, python diversidade.py, python painel.py e node testar.cjs. O primeiro script preserva arquivos existentes. O inventário cobre 44 arquivos, mas os testes de conteúdo se concentram nas tabelas citadas. A prévia funciona sem servidor. O teste de lógica usa elementos simulados para os 28 recortes e duas faixas de idade. Não houve alteração do PostGIS. As bases brutas ficam em originais/IBGE/diversidade.
