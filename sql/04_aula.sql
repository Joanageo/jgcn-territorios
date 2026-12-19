-- 1. SELECT escolhe colunas. FROM indica a fonte. WHERE filtra linhas.
SELECT uf, populacao, etnias, linguas5, terras_funai_2026
FROM territorios.painel_uf
WHERE uf = 'PE';

-- 2. JOIN liga o código ao nome. ORDER BY ordena e LIMIT exibe três linhas.
SELECT p.nome, e.declaracoes
FROM territorios.etnias_uf AS e
JOIN territorios.povos_indigenas AS p ON p.codigo=e.codigo
WHERE e.uf='PE'
ORDER BY e.declaracoes DESC, p.nome LIMIT 3;

-- 3. GROUP BY reúne linhas da mesma terra. HAVING filtra grupos após a contagem.
-- Uma terra com três UFs gera três vínculos, mas só um código de terra.
SELECT count(*) AS terras_multiuf, sum(n-1) AS vinculos_extras
FROM (SELECT terra, count(*) AS n FROM territorios.terras_uf
      GROUP BY terra HAVING count(*)>1) AS grupos;

-- 4. LEFT JOIN mantém UFs sem registro. COUNT(t.codigo) ignora os nulos.
-- NULLIF deixa o resultado em branco quando não há cobertura na camada.
SELECT e.uf, nullif(count(t.codigo),0) AS terras_na_camada
FROM territorios.estados e
LEFT JOIN territorios.terras_uf v ON v.uf=e.uf
LEFT JOIN territorios.terras_indigenas t ON t.codigo=v.terra
GROUP BY e.uf ORDER BY e.uf;

-- 5. Demonstração espacial entre datas distintas, sem inferir pertencimento.
-- EXISTS conta cada ocorrência uma vez mesmo quando mais de um polígono a cobre.
-- ST_Covers inclui a borda. FILTER restringe apenas a contagem indicada.
SELECT count(*) AS ocorrencias_pe, count(DISTINCT o.localidade) AS localidades_pe,
 count(*) FILTER (WHERE o.revisar) AS em_revisao,
 count(*) FILTER (WHERE NOT o.revisar AND EXISTS (
   SELECT 1 FROM territorios.terras_indigenas t WHERE ST_Covers(t.geom,o.geom)
 )) AS ocorrencias_sem_alerta_cobertas_por_poligono_2026
FROM territorios.mapa_ocorrencias o WHERE o.uf='PE';
