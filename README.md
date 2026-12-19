# JGCN Territórios
**Joana Nascimento · Atlas de povos indígenas, comunidades quilombolas e indicadores ambientais do Brasil**

[Explorar o WebGIS](https://joanageo.github.io/jgcn-territorios/) · [Ficha territorial](https://joanageo.github.io/jgcn-territorios/webgis/#ficha) · [Método da ficha](FICHA.md)

Selecione uma UF, explore as localidades por município ou pesquise por etnia, língua e terra indígena. Os dados são agregados e os limites generalizados para consulta. O atlas não substitui levantamentos cadastrais ou atos oficiais.

O diretório webgis contém a aplicação estática completa. Para uso offline, baixe o repositório e abra webgis/index.html. As referências a projetos QGIS, pastas de trabalho e resultados intermediários abaixo descrevem o ambiente local de preparação. Esses arquivos não acompanham o site. As instruções de banco são opcionais.

## Inventário inicial de 16/12/2026


Abra [Abrir-Territorios.cmd](Abrir-Territorios.cmd) para iniciar o GeoLab e consultar as três camadas locais em [Territorios.qgz](Territorios.qgz). A auditoria usa o GeoPackage derivado, sem importar tabelas no PostGIS. O esquema previsto é territorios. Para revisar coordenadas, filtre "revisar" = 1 nas camadas do IBGE.

## O que contar

Consulte o [painel de 27 UFs](derivados/estados.csv), o [controle geométrico](derivados/qualidade.csv), as [fases](derivados/fases.csv) e o [manifesto com endereços oficiais e SHA-256](derivados/manifesto.csv). Cada hash identifica os bytes da cópia local. Os originais estão separados por instituição, sem simplificação aplicada nesta etapa. Escala e generalização de origem ainda precisam de confirmação antes de medir áreas.

| Fonte | Unidade e referência | Leitura |
|---|---|---|
| IBGE LI, Censo 2022, arquivo de 19/09/2025 | 10.958 ocorrências ID_LI, 8.579 códigos CD_LI, 640 municípios | LI_registros conta ocorrências. LI_codigos conta códigos distintos de localidade. Não estima etnias ou aldeias. |
| IBGE LQ, Censo 2022, arquivo de 25/07/2024 | 8.441 localidades CD_LQ, 7.666 códigos IDCQ0001 de comunidade declarada, 1.208 municípios | LQ_registros conta localidades. LQ_codigos conta comunidades declaradas com localidade associada. |
| Funai, extração WFS de 16/12/2026 | 668 códigos terrai_cod na camada poligonal, 143 sem data_atual | TI_codigos conta cada terra em cada UF citada. A soma estadual pode repetir terras. Áreas em estudo sem polígonos não são cobertas. |
| Fundação Cultural Palmares, posição de 14/04/2025 | 3.158 linhas, 3.151 processos distintos, 68 linhas com separador de códigos municipais | FCP_linhas conta registros da planilha de certificadas. Uma linha traz CERTIFCADA. Preservamos a grafia. Não vincular por nome isolado. |
| Incra, títulos expedidos, página atualizada em 09/09/2026 | PDF de seis páginas, conferência documental | Distinguir título parcial e integral, órgão expedidor e cláusulas suspensivas. Ainda sem contagem consolidada ou polígonos verificados. |

Em Pernambuco, 731 ocorrências indígenas correspondem a 416 códigos de localidade. Há 621 localidades quilombolas e 566 códigos de comunidade declarada. As 163 linhas da Palmares têm universo e data diferentes. Dividir 163 por 566 não mede cobertura da certificação. Uma célula vazia indica ausência de registro no arquivo consultado, sem inferir ausência de povos.

## Qualidade e uso

As três camadas estão em SIRGAS 2000 geográfico (EPSG:4674). Nenhuma geometria nula, vazia ou inválida. Validade geométrica não comprova posição correta. Comparamos atributos e geometria por eixo com tolerância de 0,00001 grau para triagem. Divergiram 21 ocorrências LI e uma LQ. O leitor alertou sobre vírgulas decimais em Lat_d e Long_d. Mantivemos a geometria original e marcamos as divergências, sem deslocar pontos. Não calcular áreas diretamente em graus.

A Funai registra seis rótulos nesta extração, incluindo Encaminhada RI. Conferir modalidade e documentação antes de explicar o fluxo. A fase é da terra, não do povo. O campo de etnia da terra não define língua falada. Consultar tabelas de etnias e línguas do Censo 2022 e validar escala, sigilo e denominadores. Organizações representativas exigem outra fonte.

Antes de publicar, revisar licenças, atribuição, atualidade, sensibilidade e possíveis identificações indiretas. Priorizar agregados estaduais. Não publicar pontos, identificadores de revisão ou cópias brutas. O serviço cartográfico do Incra não resolveu por DNS. A relação de títulos não o substitui.

## Reprodução local

Na pasta do projeto, use Python com requests, geopandas, pyogrio, pandas e openpyxl. Execute python baixar.py para obter arquivos ausentes, python auditar.py para recalcular as tabelas e o GeoPackage e projeto.py no Python do QGIS 3.44 para reconstruir o projeto. Feche o projeto antes de regenerar. O download da Funai nesta máquina exigiu Invoke-WebRequest com a URL de fontes.json por falha na cadeia de certificados do Python. Não desative a validação TLS. O WFS é dinâmico. Preserve a cópia atual e crie outro diretório para comparar edições. Os testes de totais são específicos desta versão.

## Diversidade e situação fundiária
[Guia da auditoria](INDIGENAS.md) · [Prévia interativa local](Previa-indigena.html)

## Banco relacional instalado
[Aula e modelo de dados](POSTGIS.md) · [Abrir pelo PostGIS](Abrir-Territorios-PostGIS.cmd) · [Consultas comentadas](sql/04_aula.sql). O inventário acima descreve a etapa inicial em arquivo.

## Cartografia nacional
[WebGIS local](webgis/index.html) · [Aula e método](CARTOGRAFIA.md) · [Exportação SQL](sql/05_webgis.sql)

[Controles de camadas e guia prático](CARTOGRAFIA.md) · [Gerador dos limites](exportar_limites.py). A prévia utiliza TI da Funai, UC do MMA e TQ do IBGE, sem alterar o PostGIS.

[Busca estadual de etnias e línguas](webgis/index.html#busca) · [Código e gráfico](webgis/busca.js) · [Aula](CARTOGRAFIA.md)

