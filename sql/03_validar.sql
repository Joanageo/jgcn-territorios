-- Validações executadas antes de confirmar a carga e reutilizáveis depois dela.
SET LOCAL search_path=territorios,public;
DO $$
BEGIN
 IF (SELECT count(*) FROM painel_uf)<>27 OR
 (SELECT sum(populacao) FROM painel_uf)<>1694836 OR
 (SELECT sum(fala5) FROM painel_uf)<>433980 OR
 (SELECT sum(fala2) FROM painel_uf)<>474856 OR
 (SELECT count(*) FROM povos_indigenas)<>391 OR
 (SELECT count(*) FROM linguas_indigenas)<>295 OR
 EXISTS(SELECT FROM painel_uf p WHERE etnias<>(SELECT count(*) FROM etnias_uf e WHERE e.uf=p.uf)) OR
 (SELECT count(*) FROM terras_indigenas)<>668 OR
 (SELECT count(*) FROM terras_uf)<>688 OR
 (SELECT count(DISTINCT terra) FROM terras_uf)<>668 OR
 (SELECT count(*) FROM localidades_indigenas)<>8579 OR
 (SELECT count(*) FROM mapa_ocorrencias)<>10958 OR
 (SELECT count(*) FROM mapa_quilombolas)<>8441 OR
 (SELECT count(DISTINCT comunidade) FROM mapa_quilombolas)<>7666 OR
 (SELECT count(*) FROM mapa_ocorrencias WHERE revisar)<>21 OR
 (SELECT count(*) FROM mapa_quilombolas WHERE revisar)<>1
 THEN RAISE EXCEPTION 'Totais divergentes. Confira a edição dos arquivos antes da carga.';
 END IF;
END $$;
SELECT uf,populacao,etnias,linguas5,terras_funai_2026 FROM painel_uf WHERE uf IN ('PE','AM','MT');
