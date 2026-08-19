-- Eu, Lara, substituo SEU_PROJETO pelo identificador do meu projeto no BigQuery antes de executar esta consulta.
SELECT
  ano_mes,
  ROUND(100 * SAFE_DIVIDE(SUM(IF(teve_algum_sintoma, peso_pessoa, 0)), SUM(IF(teve_algum_sintoma IS NOT NULL, peso_pessoa, 0))), 2) AS pessoas_com_sintomas_pct,
  ROUND(100 * SAFE_DIVIDE(SUM(IF(fez_teste, peso_pessoa, 0)), SUM(IF(fez_teste IS NOT NULL, peso_pessoa, 0))), 2) AS fez_teste_pct,
  ROUND(100 * SAFE_DIVIDE(SUM(IF(isolamento_intenso, peso_pessoa, 0)), SUM(IF(isolamento_intenso IS NOT NULL, peso_pessoa, 0))), 2) AS isolamento_intenso_pct,
  ROUND(100 * SAFE_DIVIDE(SUM(IF(tem_mascaras, peso_pessoa, 0)), SUM(IF(tem_mascaras IS NOT NULL, peso_pessoa, 0))), 2) AS domicilios_com_mascaras_pct
FROM `SEU_PROJETO.pnad_covid.analitica`
GROUP BY ano_mes
ORDER BY ano_mes;
