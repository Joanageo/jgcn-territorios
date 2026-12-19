-- Executar via psql -1 -v ON_ERROR_STOP=1 a partir da pasta do projeto.
\ir 01_estrutura.sql
\copy territorios.estados FROM 'derivados/carga/estados.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\copy territorios.municipios FROM 'derivados/carga/municipios.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\copy territorios.populacao_indigena FROM 'derivados/carga/populacao_indigena.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\copy territorios.povos_indigenas FROM 'derivados/carga/povos_indigenas.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\copy territorios.etnias_uf FROM 'derivados/carga/etnias_uf.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\copy territorios.linguas_indigenas FROM 'derivados/carga/linguas_indigenas.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\copy territorios.linguas_uf FROM 'derivados/carga/linguas_uf.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\copy territorios.situacao_fundiaria FROM 'derivados/carga/situacao_fundiaria.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\copy territorios.terras_indigenas FROM 'derivados/carga/terras_indigenas.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\copy territorios.terras_uf FROM 'derivados/carga/terras_uf.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\copy territorios.localidades_indigenas FROM 'derivados/carga/localidades_indigenas.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\copy territorios.ocorrencias_indigenas FROM 'derivados/carga/ocorrencias_indigenas.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\copy territorios.comunidades_quilombolas FROM 'derivados/carga/comunidades_quilombolas.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\copy territorios.localidades_quilombolas FROM 'derivados/carga/localidades_quilombolas.csv' WITH (FORMAT csv, ENCODING 'UTF8')
\ir 02_consultas.sql
\ir 03_validar.sql
