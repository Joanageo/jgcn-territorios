-- O índice GiST acelera pesquisas pela posição das geometrias.
CREATE INDEX ti_espacial ON terras_indigenas USING gist(geom);
CREATE INDEX li_espacial ON ocorrencias_indigenas USING gist(geom);
CREATE INDEX lq_espacial ON localidades_quilombolas USING gist(geom);
CREATE INDEX ocorrencias_por_local ON ocorrencias_indigenas(localidade);
CREATE INDEX terras_por_uf ON terras_uf(uf);
-- Agregar primeiro evita multiplicar linhas ao unir terras, línguas e etnias.
CREATE VIEW painel_uf AS
SELECT e.codigo,e.nome,e.uf,p.populacao,p.etnias,p.linguas5,p.base2,p.fala2,p.base5,p.fala5,
 round(100.0*p.fala2/nullif(p.base2,0),2) AS pct_fala2,
 round(100.0*p.fala5/nullif(p.base5,0),2) AS pct_fala5,
 t.terras AS terras_funai_2026,i.locais AS localidades_indigenas_2022,
 q.locais AS localidades_quilombolas_2022,q.comunidades AS comunidades_2022
FROM estados e JOIN populacao_indigena p USING(uf)
LEFT JOIN (SELECT uf,count(*) terras FROM terras_uf GROUP BY uf) t USING(uf)
LEFT JOIN (SELECT m.uf,count(*) locais FROM localidades_indigenas l JOIN municipios m ON l.municipio=m.codigo GROUP BY m.uf) i USING(uf)
LEFT JOIN (SELECT m.uf,count(*) locais,count(DISTINCT l.comunidade) comunidades FROM localidades_quilombolas l JOIN municipios m ON l.municipio=m.codigo GROUP BY m.uf) q USING(uf);
CREATE VIEW mapa_ocorrencias AS
SELECT o.id,o.localidade,m.uf,m.nome AS municipio,o.revisar,o.geom
FROM ocorrencias_indigenas o JOIN localidades_indigenas l ON l.codigo=o.localidade
JOIN municipios m ON m.codigo=l.municipio;
CREATE VIEW mapa_quilombolas AS
SELECT l.codigo,l.comunidade,m.uf,m.nome AS municipio,l.revisar,l.geom
FROM localidades_quilombolas l JOIN municipios m ON m.codigo=l.municipio;
