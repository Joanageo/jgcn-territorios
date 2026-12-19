-- A execução em transação impede uma carga parcial. Se o esquema existir, pare.
CREATE SCHEMA territorios;
SET LOCAL search_path = territorios, public;

-- Cadastro das UFs. UNIQUE permite utilizar a sigla como chave estrangeira.
CREATE TABLE estados (
 codigo text PRIMARY KEY CHECK(codigo ~ '^[0-9]{2}$'),
 nome text NOT NULL UNIQUE, uf text NOT NULL UNIQUE CHECK(length(uf)=2)
);
-- Nomes da malha 2025, sem transferir os limites para 2022.
CREATE TABLE municipios (
 codigo text PRIMARY KEY CHECK(codigo ~ '^[0-9]{7}$'),
 nome text NOT NULL, uf text NOT NULL REFERENCES estados(uf)
);
-- Uma linha por UF no Censo 2022. O Brasil fica fora para não duplicar as somas.
CREATE TABLE populacao_indigena (
 uf text PRIMARY KEY REFERENCES estados(uf), populacao integer NOT NULL,
 base2 integer NOT NULL, fala2 integer NOT NULL,
 base5 integer NOT NULL, fala5 integer NOT NULL,
 etnias integer NOT NULL, linguas5 integer NOT NULL,
 CHECK(populacao>=base2 AND base2>=base5 AND base5>=0),
 CHECK(fala2 BETWEEN 0 AND base2 AND fala5 BETWEEN 0 AND base5),
 CHECK(etnias>0 AND linguas5>0)
);
-- Catálogos de categorias censitárias e relações muitos para muitos.
CREATE TABLE povos_indigenas (codigo text PRIMARY KEY, nome text NOT NULL);
CREATE TABLE linguas_indigenas (codigo text PRIMARY KEY, nome text NOT NULL);
CREATE TABLE etnias_uf (
 uf text REFERENCES estados(uf), codigo text REFERENCES povos_indigenas,
 declaracoes integer NOT NULL CHECK(declaracoes>0), PRIMARY KEY(uf,codigo)
);
CREATE TABLE linguas_uf (
 uf text REFERENCES estados(uf), codigo text REFERENCES linguas_indigenas,
 declaracoes integer NOT NULL CHECK(declaracoes>0), PRIMARY KEY(uf,codigo)
);
-- A modalidade e a fase são atributos distintos da terra na extração da Funai.
CREATE TABLE situacao_fundiaria (fase text PRIMARY KEY);
CREATE TABLE terras_indigenas (
 codigo integer PRIMARY KEY, nome text NOT NULL, modalidade text NOT NULL,
 fase text NOT NULL REFERENCES situacao_fundiaria, data_atual date,
 geom geometry(MultiPolygon,4674) NOT NULL CHECK(ST_IsValid(geom) AND NOT ST_IsEmpty(geom))
);
CREATE TABLE terras_uf (
 terra integer REFERENCES terras_indigenas, uf text REFERENCES estados(uf),
 PRIMARY KEY(terra,uf)
);
-- Uma localidade indígena pode ter várias ocorrências pontuais.
CREATE TABLE localidades_indigenas (
 codigo text PRIMARY KEY, municipio text NOT NULL REFERENCES municipios
);
CREATE TABLE ocorrencias_indigenas (
 id text PRIMARY KEY, localidade text NOT NULL REFERENCES localidades_indigenas,
 revisar boolean NOT NULL, geom geometry(Point,4674) NOT NULL CHECK(ST_IsValid(geom) AND NOT ST_IsEmpty(geom))
);
-- Código de comunidade declarada no Censo. Não equivale à certificação da Palmares.
CREATE TABLE comunidades_quilombolas (codigo text PRIMARY KEY);
CREATE TABLE localidades_quilombolas (
 codigo text PRIMARY KEY, comunidade text NOT NULL REFERENCES comunidades_quilombolas,
 municipio text NOT NULL REFERENCES municipios, revisar boolean NOT NULL,
 geom geometry(Point,4674) NOT NULL CHECK(ST_IsValid(geom) AND NOT ST_IsEmpty(geom))
);
COMMENT ON TABLE populacao_indigena IS 'IBGE 2022 C12, C13, S3 e S7. Sufixos 2 e 5 indicam idades mínimas em anos.';
COMMENT ON TABLE linguas_uf IS 'C26, 2 anos ou mais. Múltiplas declarações por pessoa.';
COMMENT ON TABLE etnias_uf IS 'C25. Até duas etnias declaradas por pessoa.';
COMMENT ON TABLE terras_indigenas IS 'Funai, camada poligonal de 16/12/2026. Não usar como limite censitário de 2022.';
COMMENT ON TABLE municipios IS 'Nomes da malha IBGE 2025, incluindo unidades especiais. Sem limites.';
