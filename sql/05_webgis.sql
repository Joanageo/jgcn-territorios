-- Uma linha por UF. A view já evita somar populações repetidas.
\copy (SELECT * FROM territorios.painel_uf ORDER BY codigo) TO 'derivados/web/uf.csv' CSV HEADER
-- Cada grupo é reduzido a uma linha por município ANTES das junções.
-- Não transformamos ausência de registro em zero.
CREATE TEMP VIEW municipal AS
WITH i AS (
 SELECT municipio, count(*) AS li FROM territorios.localidades_indigenas GROUP BY municipio
), q AS (
 SELECT municipio,count(*) AS lq,count(DISTINCT comunidade) AS cq
 FROM territorios.localidades_quilombolas GROUP BY municipio
)
SELECT m.codigo,m.nome,m.uf,i.li,q.lq,q.cq FROM territorios.municipios m
LEFT JOIN i ON i.municipio=m.codigo LEFT JOIN q ON q.municipio=m.codigo;
\copy (SELECT * FROM municipal ORDER BY codigo) TO 'derivados/web/municipios.csv' CSV HEADER
-- Contagem nacional usa cada terra uma vez. Cada UF usa seus próprios vínculos.
CREATE TEMP VIEW fases AS
SELECT 'BR' AS uf, modalidade, fase, count(*) AS n FROM territorios.terras_indigenas GROUP BY modalidade,fase
UNION ALL
SELECT u.uf,t.modalidade,t.fase,count(*) FROM territorios.terras_uf u
JOIN territorios.terras_indigenas t ON u.terra=t.codigo GROUP BY u.uf,t.modalidade,t.fase;
\copy (SELECT * FROM fases ORDER BY uf,modalidade,fase) TO 'derivados/web/fases.csv' CSV HEADER

-- A busca mantém os nomes das categorias, sem enviar células pequenas ao navegador.
CREATE TEMP VIEW busca AS
SELECT 'etnia' AS grupo,p.codigo,p.nome,e.uf,e.declaracoes
FROM territorios.povos_indigenas p JOIN territorios.etnias_uf e USING(codigo)
UNION ALL
SELECT 'lingua',l.codigo,l.nome,e.uf,e.declaracoes
FROM territorios.linguas_indigenas l JOIN territorios.linguas_uf e USING(codigo);
-- O total nacional precisa ser calculado antes do filtro estadual.
\copy (SELECT grupo,codigo,nome,CASE WHEN sum(declaracoes)>=20 THEN sum(declaracoes) END AS brasil,json_object_agg(uf,declaracoes ORDER BY uf) FILTER (WHERE declaracoes>=20) AS estados FROM busca GROUP BY grupo,codigo,nome ORDER BY grupo,nome) TO 'derivados/web/busca.csv' CSV HEADER
