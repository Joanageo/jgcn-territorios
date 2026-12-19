# JGCN Territórios · Aula de PostGIS

Abra [Abrir-Territorios-PostGIS.cmd](Abrir-Territorios-PostGIS.cmd). No QGIS, em Banco de Dados → Gerenciador BD, selecione PostgreSQL → GeoLab e abra a janela SQL. Copie uma consulta de [04_aula.sql](sql/04_aula.sql) por vez. As consultas são de leitura. O projeto [Territorios-PostGIS.qgz](Territorios-PostGIS.qgz) contém três camadas e a tabela painel_uf. A alternativa [Territorios.qgz](Territorios.qgz) continua lendo o GeoPackage local.

## 1. Leia o modelo de dados

O banco geolab contém vários esquemas. O esquema territorios agrupa os objetos deste projeto. Em territorios.estados, o ponto separa esquema e tabela. Uma linha representa um registro e uma coluna representa uma característica.

| Tabela | O que uma linha representa | Ligação |
|---|---|---|
| estados | Uma UF, com código, nome e sigla | 27 siglas únicas |
| municipios | Uma unidade da malha municipal de 2025, inclusive unidades especiais | Várias por UF. Usamos só o cadastro de nomes e códigos |
| populacao_indigena | Indicadores de uma UF em 2022 | Uma linha por UF, sem repetir o Brasil |
| povos_indigenas | Uma categoria de etnia declarada do IBGE | 391 códigos |
| etnias_uf | Declarações de uma categoria em uma UF | 4.037 pares UF e código |
| linguas_indigenas | Uma categoria de língua declarada | 295 códigos |
| linguas_uf | Declarações por língua e UF, 2 anos ou mais | 1.714 pares. O indicador linguas5 usa a tabela de 5 anos ou mais |
| situacao_fundiaria | Um rótulo de fase da Funai | Seis rótulos, sem impor ordem |
| terras_indigenas | Uma terra na camada poligonal da Funai | 668 códigos. Fase e modalidade são atributos diferentes |
| terras_uf | Vínculo de uma terra com uma UF | 688 pares. Dezenove terras aparecem em mais de uma UF |
| localidades_indigenas | Uma localidade censitária | 8.579 códigos ligados aos municípios |
| ocorrencias_indigenas | Uma ocorrência pontual | 10.958 pontos ligados às localidades |
| comunidades_quilombolas | Um código de comunidade declarada | 7.666 códigos do Censo, sem inferir certificação |
| localidades_quilombolas | Uma localidade pontual | 8.441 pontos vinculados a comunidades e municípios |

## 2. Entenda as chaves

Em [01_estrutura.sql](sql/01_estrutura.sql), CREATE SCHEMA cria o espaço do projeto. SET LOCAL search_path define onde buscar as tabelas durante a transação. CREATE TABLE define as colunas. text conserva zeros iniciais dos códigos, integer armazena contagens, date guarda datas e boolean representa verdadeiro ou falso. PRIMARY KEY impede identificadores repetidos e nulos. UNIQUE impede repetição e NOT NULL exige preenchimento. CHECK rejeita inconsistências, como mais falantes que pessoas na faixa de idade. REFERENCES exige a existência da linha referenciada.

Exemplo de relação um para muitos. O código de uma localidade se repete em várias ocorrências. O identificador da ocorrência continua único. Em Pernambuco, COUNT(*) retorna 731 e COUNT(DISTINCT localidade) retorna 416.

Exemplo de relação muitos para muitos. Uma terra abrange várias UFs e uma UF contém várias terras. Em terras_uf a chave é o par (terra, uf). É possível repetir a terra ou a UF separadamente. Repetir o mesmo par gera erro.

Não há chave entre etnia e língua. Uma declaração agregada por estado não identifica qual pessoa utiliza qual língua. Também não se atribuíram populações de 2022 aos limites de 2026.

## 3. Entenda a carga e o mapa

[preparar_carga.py](preparar_carga.py) lê os arquivos auditados, preserva os identificadores e grava CSV em derivados/carga. A geometria segue como texto com SRID. [carregar.sql](sql/carregar.sql) usa a instrução de cliente psql \copy para ler os CSV do computador. As tabelas referenciadas entram antes das dependentes. A opção -1 agrupa os comandos numa transação e ON_ERROR_STOP interrompe a execução ao primeiro erro.

geometry(Point,4674) exige pontos em SIRGAS 2000. MultiPolygon aceita uma terra dividida em partes. ST_IsValid verifica a estrutura geométrica. ST_IsEmpty detecta geometria vazia. Nenhum dos testes comprova a exatidão das coordenadas. Os 21 alertas indígenas e o alerta quilombola continuam marcados em revisar. Não calcule hectares em graus.

Em [02_consultas.sql](sql/02_consultas.sql), CREATE INDEX USING gist cria um índice espacial. CREATE VIEW salva a consulta. Ao abrir mapa_ocorrencias ou mapa_quilombolas, o banco consulta os dados e traz o nome municipal. painel_uf agrupa cada conjunto antes de fazer as junções. Assim 16 terras e 148 etnias de Pernambuco não produzem 2.368 combinações indevidas. NULLIF evita divisão por zero e ROUND arredonda o percentual.

## 4. Confira na prática

Os cinco exemplos em [04_aula.sql](sql/04_aula.sql) foram executados no GeoLab. O último encontrou em Pernambuco 731 ocorrências de 416 localidades, uma ocorrência em revisão e 446 das 730 restantes dentro ou na borda de ao menos um polígono da Funai de 2026. Trata-se de um exercício com datas distintas. Não representa moradores, classificação censitária dentro de terras nem vínculo étnico. Registros sem alerta ainda podem ter imprecisões.

## 5. Manutenção

Para conferir novamente com o GeoLab ativo, execute no PowerShell desta pasta:

~~~powershell
.\banco.ps1 -Validar
~~~

[03_validar.sql](sql/03_validar.sql) compara totais com a edição auditada e lança uma exceção se encontrar divergência. Para instalação apenas em banco sem o esquema, execute python preparar_carga.py e depois .\banco.ps1. Uma segunda criação falha de propósito para proteger o que já existe. O arquivo projeto_postgis.py recria o projeto pelo Python do QGIS e pode substituir personalizações. O painel HTML continua estático. A conexão é local e os arquivos de carga não devem ser publicados.

Veja [inventário](README.md) e [fontes e recortes](INDIGENAS.md). A planilha de certificação da Palmares e o PDF de títulos do Incra permanecem fora do relacionamento. Falta validar a camada territorial quilombola e os vínculos documentais.
