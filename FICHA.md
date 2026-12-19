# Ficha territorial · Guia de leitura e implementação

[Abrir a ficha](https://joanageo.github.io/jgcn-territorios/webgis/#ficha)

1. Digite Manoki ou o código 17302. Em [ficha.js](webgis/ficha.js), filtrarTI remove acentos e diferenças de caixa para pesquisar. O seletor apresenta nome, UF e código porque os 668 registros têm 656 nomes distintos.
2. Ao selecionar um resultado, desenharFicha usa o código para encontrar o registro, o polígono e os três entornos. fitBounds ajusta a escala. A linha tracejada representa o limite externo e a área azul representa a terra. A camada opcional de UCs ajuda a interpretar a vizinhança.
3. Troque a largura de 10 para 20 km. No exemplo de Manoki, o total interno de focos continua em 12 e o externo passa de 48 para 133. As barras mensais usam a mesma escala para interior e entorno. Azul indica interior, laranja indica entorno. A comparação não controla a área pesquisada.
4. Em Xukuru, a ficha informa ausência de cobertura integral para o PRODES. Use Imprimir / PDF para abrir a janela de impressão e escolha salvar em PDF. Expanda a lista de UCs antes da impressão para incluí-la.

## Processamento

[ficha.py](ficha.py) lê os polígonos da Funai de 16/12/2026 em SIRGAS 2000, incluindo os municípios informados no cadastro. Área em hectares pela projeção equivalente de Albers com paralelos −2° e −22°, origem −12° e meridiano −54°. A diferença em relação à área cadastral não corrige nem altera atos oficiais. Consulte as [fases na Funai](https://www.gov.br/funai/pt-br/atuacao/terras-indigenas/demarcacao-de-terras-indigenas/fases-do-processo-administrativo).

O arquivo nacional do [INPE, satélite de referência em 2025](https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/anual/Brasil_sat_ref/focos_br_ref_2025.zip) contém 136.393 identificadores únicos. covers inclui pontos na borda. Para os demais, calculamos a distância ao polígono na zona UTM do centroide. Cada intervalo externo vai de mais de zero até 5, 10 ou 20 km. Um foco pode aparecer nas fichas de várias terras. Não somar os entornos. Os pontos não são enviados ao navegador.

UCs do MMA/CNUC de julho de 2026 incluem 3.406 polígonos ativos. A relação indica contato, sobreposição ou proximidade, sem medir área de interseção. As distâncias são aproximadas. [entornos.py](entornos.py) generaliza os contornos apenas para exibição.

PRODES Amazônia Legal, camada prodes-legal-amz:yearly_deforestation do [TerraBrasilis](https://terrabrasilis.dpi.inpe.br/geoserver/ows), anos 2020 a 2025. A janela WFS vai de −60,12 a −55,24 em longitude e de −14,76 a −7,07 em latitude. Só 29 terras estão inteiramente dentro da janela. As interseções anuais são unidas antes da medição. A série registra o incremento mapeado pelo produto, sem inferir causas. Os limites de 2026 são aplicados retrospectivamente.

## Reprodução local

A página estática pode ser aberta com os arquivos já publicados. Para recalcular, mantenha as fontes da Funai em originais/Funai/TI.zip e as fontes compartilhadas em ../bases-juruena/ com os nomes uc.zip (camada cnuc_26_07_31), focos2025.zip e prodes-2020.json até prodes-2025.json. Rode python ficha.py e python entornos.py com GeoPandas, Shapely 2.1, NumPy, pandas e pyproj. O exportador de limites requer ainda a camada quilombola do IBGE. Arquivos brutos, conexão local e projetos QGIS não são distribuídos.
