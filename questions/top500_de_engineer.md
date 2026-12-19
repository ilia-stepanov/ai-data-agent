# Подготовка к интервью Senior/Staff Data Engineer за 30 дней: 500 вопросов, вероятности, проекты

Больше всего вероятности дают SQL (window functions, joins, dedup, retention), data modeling (grain, star schema, SCD2), behavioral и pipeline/system design. На них приходится примерно 60% ожидаемых вопросов за цикл, поэтому им отданы первые 8 дней и все mock-дни.

## TL;DR
- **Куда тратить время:** в статье DataDriven «Top 100 Data Engineer Interview Questions» сказано: «SQL appears in roughly 85% of loops, Python in about 70%, system design in about 65%, and data modeling in roughly 55%». Обзор DataExpert приписывает те же цифры анализу Interview Query 2024, так что первоисточник неясен. Behavioral есть везде; в Amazon Leadership Principles проверяют в каждом раунде. Spark, streaming и lakehouse важнее в продуктовых компаниях и у data-вендоров.
- **Чем отличается Staff:** технические раунды те же, но их нужно пройти быстро, чтобы осталось время на архитектуру. Решают system design с компромиссами (cost, migration, build vs buy) и истории о кросс-командном влиянии.
- **Что сделать:** 11 практических проектов за 30 дней (~17 вопросов в день), повторы через 1/3/7/14 дней, четыре mock-дня. Если времени мало — только топ-100. Вероятности — экспертная оценка на основе источников, а не измеренная статистика.

## Допущения
Международный рынок: бигтех (Meta, Amazon, Google), продуктовые компании (Uber, Airbnb, Careem, Talabat), data-вендоры (Databricks, Snowflake, Confluent). Стек Python/SQL/Spark, облако без привязки к вендору, 3 часа в день (при 2 часах сократить практику, при 4 добавить LeetCode). Для российского рынка поднять приоритет Data Vault, Greenplum и ClickHouse: в разборах senior-собесов на hacksobesov есть «Когда что использовать: Greenplum, ClickHouse или PostgreSQL?» и «Что такое Data Vault?».

## Методика вероятностей
**P** — вероятность, что вопрос или его близкая вариация прозвучит хотя бы раз за полный цикл (screen + onsite) в одной компании.
**Формула:** P ≈ P(этап есть в цикле) × P(вопрос | этап) × поправка на уровень.
- *P(этап)* — доли циклов по DataDriven, описания циклов Meta и Amazon, отчёты Glassdoor и Blind.
- *P(вопрос | этап)* — частота вопроса в независимых подборках и доля подтемы. Источники расходятся: одна страница DataDriven даёт для SQL «window functions (34%), joins (28%)…», другая — «GROUP BY and aggregation (24.5%), JOINs (19.6%), and window functions (15.1%)». Я взял среднее.
- *Поправка на уровень:* в Staff-цикле P для Staff-вопросов примерно ×2.
- Значения округлены до 5 п.п.; «<5» значит 1–4%. Уверенность: В — ≥2 независимых источника, С — 1 источник или аналогия, Н — экспертная оценка.

**Калибровка.** Final Round AI разобрал 14,096 вопросов из 566 реальных DE-сессий, собранных через Interview Copilot «between October 2023 and May 2025»; чаще всего встречались pipelines (1,057), SQL (845) и Spark (686). Это около 25 реплик на интервью вместе с follow-up. За 4–6 интервью это 100–150 реплик, из которых около 50 соответствуют разным каноническим вопросам. Сумма P по списку ≈ 54, из них около 10 — рекрутерские.

**Источники.** Большинство подборок SEO или вендорские; DataDriven сама называет свои проценты «directional». Надёжнее отчёты кандидатов и официальные страницы. **Звёздочкой (*) отмечены 58 вопросов, добавленных по экспертной оценке без найденного источника. Остальные 442 встречались хотя бы в одной просмотренной подборке или отчёте; ≥2 независимых подтверждения есть только у вопросов с уверенностью «В».**

## Вероятность этапа/темы по типам компаний (%, оценка)
|Этап/тема|Бигтех|Продуктовые|Data-вендоры|Основание|
|---|---|---|---|---|
|SQL-раунд|90–100|85–95|60–80|DataDriven «~85% of loops»; пост DataDriven «DSA Is Dead…» сам себе противоречит: 85% и 95%|
|Python/coding|80–95|60–80|70–90|DataDriven ~70%; Meta screen SQL+Python|
|Data modeling|70–95|50–70|30–50|Meta: в каждом раунде цикла; DataDriven ~55%|
|Pipeline/system design|50–70 (Staff 80–95)|60–80|80–95|DataDriven ~65%, «heavier at L5+»|
|Spark deep dive|20–40|50–70|80–95|Final Round: Spark — 686 вопросов, 3-е место|
|Streaming|15–30|30–50|50–80|Final Round: 161 вопрос|
|Lakehouse (Iceberg/Delta)|10–20|25–45|60–90|тренд 2026; оценка|
|Product sense|50–90 (Meta ~95)|40–60|10–20|Meta: начинает каждый раунд|
|Behavioral|~100|~100|~100|Amazon: LP в каждом раунде, Bar Raiser с вето|
|Cost/FinOps|10–20|20–35|30–50|оценка|
|AI/LLM data|5–15|10–25|20–40|оценка|
|Раунд с AI-ассистентом|5–20|<10|10–20|Meta: «candidates are expected to use this AI assistant» (SWE)|

**Циклы компаний.**
- *Meta:* screen SQL + Python, затем технические раунды по схеме product sense → DM → SQL → Python и ownership. В старом официальном гайде: «Three Technical Interviews: 1 hour each • Ownership Interview: 30 minutes».
- *Amazon* (страница amazon.jobs «Interview preparation for data roles» для студентов и выпускников): «This stage has three to four interviews that are 45 to 60 minutes each»; каждый интервьюер задаёт «two or three behavioral-based questions… using our Leadership Principles»; Bar Raiser.
- *Databricks* (вторичные источники): панель из 4–6 часовых интервью.
- *ОАЭ:* DE-отчётов за 2024–2026 не нашлось. В смежных ролях у Talabat «HR – Technical ×3 – Bar raiser», у noon SQL на window functions и Bar Raiser.

## Senior vs Staff
|Аспект|Senior (L5)|Staff (L6+)|
|---|---|---|
|Ожидания|Строит и отлаживает pipelines, ведёт проект в одной команде|Задаёт направление для нескольких команд, влияет без власти|
|Раунды|SQL, Python, DM, design, behavioral|Те же плюс глубокий разбор своего проекта; behavioral превращается в разговор о влиянии|
|Критерии|Корректность, edge cases, идемпотентность|Формулировка проблемы, миграции, cost, build vs buy, «изменил мнение»|
|Вопросы|127, 128, 186, 251, 75|260, 271, 466–475, 295, 389|
DataDriven на странице «Staff Data Engineer Interview» пишет: «L6 Data Engineer candidates are expected to ace them quickly so the round can pivot to architectural discussion». По той же странице L6-цикл добавляет к L5 два раунда: architectural decision и cross-functional leadership.

## Проекты (Docker Compose, локально)
- **P1 SQL** (1–70): Postgres и DuckDB, Olist, TPC-H. Артефакт: 60 запросов с EXPLAIN. Готовность: medium-задача за 15 минут.
- **P2 Python и mini-ETL** (146–185): GH Archive API → валидация → Parquet, pytest. Готовность: задача на dict/heap за 20 минут с Big-O.
- **P3 Data modeling** (71–125): Olist, NYC TLC, вариант Data Vault. Артефакт: ERD и DDL с MERGE для SCD2. Готовность: от метрики к модели за 15 минут, grain называется первым.
- **P4 Spark** (186–240): NYC TLC за 1–3 года; skew, salting, AQE. Артефакт: Spark UI «до/после». Готовность: диагноз медленного job.
- **P5 Streaming** (336–380): Kafka (KRaft), Flink или Spark SS, Wikimedia EventStreams, Debezium. Артефакт: окна с watermark, DLQ, idempotent sink. Готовность: объяснить end-to-end exactly-once.
- **P6 Lakehouse** (426–465): MinIO, Iceberg REST catalog, Spark и Trino. Артефакт: бенчмарк CoW vs MoR. Готовность: нарисовать слои метаданных.
- **P7 Оркестрация** (296–335): Airflow, dbt-core, GitHub Actions. Артефакт: backfill за 90 дней без дублей. Готовность: повторный запуск даёт тот же результат.
- **P8 DQ, governance, cost** (381–425): Great Expectations или Soda, data contract в YAML, OpenLineage. Готовность: план «−30% стоимости» с цифрами.
- **P9 System design** (251–295): шаблон «требования → оценки → ingest → storage → processing → serving → DQ → cost». Артефакт: 8 диаграмм с ADR. Готовность: 45 минут вслух.
- **P10 ML/AI** (476–500): pgvector или Qdrant, Feast, MovieLens, Wikipedia. Артефакт: RAG-ingestion с re-embedding. Готовность: объяснить chunking, freshness, ACL.
- **P11 Behavioral и Staff** (126–145, 241–250, 466–475): 12–15 STAR-историй с метриками, ADR по своему проекту. Готовность: 2–3 минуты на историю, выдерживает 3 уровня follow-up.

## План на 30 дней
День — 3 часа: 20 минут повтора (вопросы с P≥20% из дней D−1, D−3, D−7, D−14), 2 часа практики, 40 минут ответов вслух. Mock-дни — 3–4 часа.

|Д|Проект: задача|Вопросы|Повтор|
|---|---|---|---|
|1|P1: Postgres и DuckDB, Olist; window functions|1–18|—|
|2|P1: joins, fanout, DAU, retention|19–36|1|
|3|P1: gaps-and-islands, воронки, таймер|37–53|2|
|4|P1: EXPLAIN и партиции на TPC-H|54–70|3,1|
|5|P3: star schema Olist, SCD2 через MERGE|71–88|4,2|
|6|P3: product sense → схема, Data Vault|89–106|5,3|
|7|**Mock 1:** SQL + DM + behavioral; банк STAR|126–145|6,4|
|8|P3: snapshot-факты, late-arriving, bridge|107–125|7,5,1|
|9|P2: mini-ETL API→Parquet|146–165|8,6,2|
|10|P2: задачи dict/heap + pytest; 1 сессия с AI|166–185|9,7,3|
|11|P4: Spark UI, shuffle, joins|186–203|10,8,4|
|12|P4: skew, AQE, small files|204–221|11,9,5|
|13|P4: OOM, sizing, форматы|222–240|12,10,6|
|14|**Mock 2:** Python + Spark + LP|241–250|13,11,7|
|15|P9: batch ETL, clickstream|251–265|14,12,8,1|
|16|P9: CDC, backfill, A/B|266–280|15,13,9,2|
|17|P9: миграция, GDPR, trade-offs|281–295|16,14,10,3|
|18|P7: Airflow, logical date, backfill|296–315|17,15,11,4|
|19|P7: dbt incremental, tests; CI|316–335|18,16,12,5|
|20|P5: Kafka + Flink, watermark|336–355|19,17,13,6|
|21|**Mock 3:** streaming system design|356–365|20,18,14,7|
|22|P5: EOS sink, DLQ, Debezium|366–380|21,19,15,8|
|23|P8: GE/Soda, data contract|381–395|22,20,16,9|
|24|P8: PII, RBAC, lineage|396–410|23,21,17,10|
|25|P8: cost attribution, postmortem|411–425|24,22,18,11|
|26|P6: Iceberg MERGE, evolution|426–445|25,23,19,12|
|27|P6: compaction, CoW/MoR|446–465|26,24,20,13|
|28|**Mock 4:** Staff-цикл|466–475|27,25,21,14|
|29|P10: RAG-ingestion, Feast|476–490|28,26,22,15|
|30|P10 + финальный mock, прогон топ-100|491–500|29,27,23,16|

**Топ-100 (сокращённый вариант):** 1–30, 71–84, 126–138, 143, 144, 146–148, 151, 186–197, 232, 241, 242, 251–259, 264, 286, 287, 296, 297, 306, 307, 337, 338, 381, 383, 384, 467. Схема: 10 дней по 10 вопросов, mock на 5-й и 10-й день. Сумма P ≈ 30, то есть больше половины ожидаемых вопросов цикла.

## Полный список 500 вопросов
Коды. Ур: S — Senior, St — Staff, B — оба. Эт: Scr — recruiter/phone screen, SQL, Cod — coding, SD — system design, DM — data modeling, DD — deep dive, Beh — behavioral. Ув: В/С/Н. Д — день. Тема — проект.

### P1 SQL-аналитика
|№|Вопрос|Ур|Эт|P%|Ув|Д|
|---|---|---|---|---|---|---|
|1|Top-N в группе: ROW_NUMBER/RANK, ties|B|SQL|55|В|1|
|2|ROW_NUMBER vs RANK vs DENSE_RANK|B|SQL|45|В|1|
|3|N-я по величине зарплата (всего и по отделу)|B|SQL|40|В|1|
|4|Running total через SUM() OVER|B|SQL|40|В|1|
|5|DoD/MoM через LAG/LEAD|B|SQL|40|В|1|
|6|Dedup: последняя запись по ключу|B|SQL|40|В|1|
|7|Типы JOIN; почему LEFT JOIN вернул больше строк|B|SQL|35|В|1|
|8|WHERE vs HAVING|B|SQL|30|В|1|
|9|Revenue удвоилась после join (fanout)|B|SQL|30|В|1|
|10|Anti-join тремя способами; NOT IN и NULL|B|SQL|30|В|1|
|11|DAU/MAU, stickiness|B|SQL|30|В|1|
|12|Retention D1/D7/D30 по когортам|B|SQL|30|В|1|
|13|Gaps-and-islands: N дней подряд|B|SQL|30|В|1|
|14|Rolling 7-day avg; ROWS vs RANGE|B|SQL|25|В|1|
|15|Воронка через conditional aggregation|B|SQL|25|В|1|
|16|Медленный запрос: EXPLAIN, pruning, pushdown|B|SQL|25|В|1|
|17|COUNT(*) vs COUNT(col) vs COUNT(DISTINCT)|B|SQL|20|В|1|
|18|NULL в joins, агрегатах, NOT IN|B|SQL|20|В|1|
|19|CTE vs subquery vs temp table; recursive CTE|B|SQL|20|В|2|
|20|Pivot через SUM(CASE WHEN)|B|SQL|20|В|2|
|21|Доля от итога группы|B|SQL|20|С|2|
|22|Sessionization по 30 минутам|B|SQL|20|В|2|
|23|A, затем B за X минут без взрыва join|B|SQL|15|С|2|
|24|Median/PERCENTILE_CONT|B|SQL|15|С|2|
|25|Сотрудник получает больше менеджера (self-join)|B|SQL|15|В|2|
|26|FIRST_VALUE/LAST_VALUE: ловушка frame|B|SQL|15|С|2|
|27|YoY рост по месяцам|B|SQL|15|С|2|
|28|Diff двух версий таблицы (FULL JOIN + hash)|B|SQL|15|С|2|
|29|Mutual friends / рекомендации друзей|B|SQL|15|С|2|
|30|Top-3 водителя по заработку в городе|B|SQL|15|С|2|
|31|Cancellation rate по дням без забаненных|B|SQL|15|С|2|
|32|UNION vs UNION ALL; INTERSECT/EXCEPT|B|SQL|15|С|2|
|33|Date spine: пропущенные дни = 0|B|SQL|15|С|2|
|34|NULLIF, integer division|B|SQL|10|С|2|
|35|MERGE/upsert: семантика|B|SQL|10|С|2|
|36|Индексы: B-tree, covering; OLAP|B|SQL|10|С|2|
|37|Default frame: подвохи|B|SQL|10|С|3|
|38|Максимум одновременных сессий|B|SQL|10|С|3|
|39|Гистограмма пользователей по числу заказов|B|SQL|10|С|3|
|40|Correlated subquery vs window|B|SQL|10|С|3|
|41|Churn: активен в прошлом месяце, не в этом|B|SQL|10|С|3|
|42|Org chart через recursive CTE|B|SQL|10|С|3|
|43|Merge пересекающихся интервалов|B|SQL|10|С|3|
|44|Атрибуция first/last-touch|B|SQL|10|С|3|
|45|Ранжирование без RANK()|B|SQL|10|С|3|
|46|APPROX_COUNT_DISTINCT (HLL)|B|SQL|10|С|3|
|47|Почему не работает partition pruning|B|SQL|10|С|3|
|48|OLTP vs OLAP, row vs columnar|B|Scr|10|В|3|
|49|Isolation levels|B|Scr|10|С|3|
|50|1NF–3NF; когда денормализовать|B|Scr|10|С|3|
|51|N-я покупка; время между 1-й и 2-й|B|SQL|10|С|3|
|52|Тот же день прошлой недели|B|SQL|5|С|3|
|53|Аномалии > 3σ rolling window|B|SQL|5|С|3|
|54|Regex: домен из email|B|SQL|5|С|4|
|55|JSON/arrays: UNNEST, LATERAL|B|SQL|5|С|4|
|56|UTC → локальный день|B|SQL|5|С|4|
|57|As-of / range join|B|SQL|5|С|4|
|58|Skew в distributed SQL join|S|SQL|5|С|4|
|59*|QUALIFY и альтернативы|B|SQL|5|Н|4|
|60|Materialized view vs view vs table|B|SQL|5|С|4|
|61|Clustering/sort keys (Snowflake/Redshift/BQ)|B|SQL|5|С|4|
|62|Метрика упала на 10%: расследование SQL|B|SQL|10|В|4|
|63|SCD2 из дневных snapshot через LAG|B|SQL|5|С|4|
|64*|Ratio of sums vs avg of ratios|B|SQL|5|Н|4|
|65|Stored procedures/UDF|B|SQL|<5|С|4|
|66|GROUPING SETS/ROLLUP/CUBE|B|SQL|<5|С|4|
|67*|Locks/deadlocks в OLTP-источнике|B|Scr|<5|Н|4|
|68*|Window в ClickHouse/Greenplum|B|SQL|<5|Н|4|
|69|Логический порядок выполнения SELECT|B|Scr|10|С|4|
|70*|Воспроизводимый sampling|B|SQL|<5|Н|4|

### P3 Data modeling
|№|Вопрос|Ур|Эт|P%|Ув|Д|
|---|---|---|---|---|---|---|
|71|Star schema для e-commerce|B|DM|40|В|5|
|72|Grain: почему объявлять первым|B|DM|40|В|5|
|73|SCD Type 1/2/3|B|DM|40|В|5|
|74|Fact vs dimension; additive measures|B|DM|30|В|5|
|75|SCD2: MERGE, effective dates, is_current|B|DM|30|В|5|
|76|Product sense → метрики → схема|B|DM|30|В|5|
|77|Star vs snowflake|B|DM|25|В|5|
|78|Surrogate vs natural key|B|DM|20|В|5|
|79|Нормализация vs wide table (OBT)|B|DM|20|В|5|
|80|Модель поездок ride-sharing|B|DM|20|В|5|
|81|Many-to-many: bridge table|B|DM|15|В|5|
|82|Late-arriving facts/dimensions|B|DM|15|В|5|
|83|Transaction/periodic/accumulating snapshot|B|DM|15|В|5|
|84|Conformed dimensions, bus matrix|B|DM|15|С|5|
|85|Data Vault vs Kimball|B|DM|15|В|5|
|86|Kimball vs Inmon|B|DM|15|С|5|
|87|Medallion и dimensional|B|DM|15|В|5|
|88|Модель соцсети|B|DM|15|С|5|
|89|Зачем date dimension|B|DM|10|С|6|
|90|Degenerate и junk dimension|B|DM|10|С|6|
|91|Factless fact|B|DM|10|С|6|
|92|Подписки со сменой плана|B|DM|10|С|6|
|93|Marketplace: hosts, listings, bookings|B|DM|10|С|6|
|94|Refunds и корректировки|B|DM|10|С|6|
|95|Partition/cluster key факта|B|DM|10|С|6|
|96|Clickstream: wide vs EAV vs JSON|B|DM|10|С|6|
|97|Schema evolution в marts|B|DM|10|С|6|
|98|Semantic/metric layer|S|DM|10|С|6|
|99|OLTP 3NF → warehouse|B|DM|10|С|6|
|100|Food delivery: orders, couriers|B|DM|10|С|6|
|101|Point-in-time join к SCD2|B|DM|10|С|6|
|102|Иерархии категорий|B|DM|5|С|6|
|103|Mini-dimension|B|DM|5|С|6|
|104|SCD Type 4/6|B|DM|5|С|6|
|105*|Activity schema|B|DM|<5|Н|6|
|106*|Бронирования перелётов и отелей|B|DM|5|Н|6|
|107|Модель A/B-экспериментов|B|DM|10|С|8|
|108|Snapshot остатков склада|B|DM|5|С|8|
|109|Мультивалютные факты|B|DM|5|С|8|
|110|GDPR-удаления в измерениях|B|DM|5|С|8|
|111|DV 2.0: hash keys, PIT, bridge|B|DM|5|С|8|
|112*|Anchor modeling|B|DM|<5|Н|8|
|113|Data mesh: data products|St|DM|5|С|8|
|114|Слои dbt: staging/marts|B|DM|5|С|8|
|115|Одна модель для BI и ML|B|DM|5|С|8|
|116|CDC-поток в SCD2|B|DM|10|С|8|
|117|Nested/repeated под columnar|B|DM|5|С|8|
|118|Impressions/clicks/conversions|B|DM|10|С|8|
|119|Предагрегированные rollups|B|DM|5|С|8|
|120*|Geo-данные (H3)|B|DM|<5|Н|8|
|121|Identity resolution|B|DM|5|С|8|
|122*|Multi-tenant SaaS|B|DM|5|Н|8|
|123|Data dictionary|B|DM|<5|С|8|
|124|Ревью плохой схемы|S|DM|5|С|8|
|125|Сверка модели с источником|B|DM|5|С|8|

### P2 Python и mini-ETL
|№|Вопрос|Ур|Эт|P%|Ув|Д|
|---|---|---|---|---|---|---|
|146|Разбор логов, агрегация через dict|B|Cod|35|В|9|
|147|Top-K частых (Counter, heap)|B|Cod|25|В|9|
|148|Flatten вложенного JSON|B|Cod|20|В|9|
|149|Merge intervals|B|Cod|15|В|9|
|150|Two-sum / hash map|B|Cod|15|С|9|
|151|Файл больше памяти: генераторы|B|Cod|20|В|9|
|152|Слить два отсортированных потока|B|Cod|15|С|9|
|153|Mini-ETL: CSV→validate→write|B|Cod|15|В|9|
|154|pandas: groupby/merge/pivot|B|Cod|15|В|9|
|155|Генераторы vs списки|B|Cod|15|С|9|
|156|API: пагинация, retries, backoff|B|Cod|15|С|9|
|157|Moving average по потоку|B|Cod|10|С|9|
|158|Скобки, stack|B|Cod|10|С|9|
|159|Сортировка по нескольким ключам|B|Cod|10|С|9|
|160|Big-O; сложность dict/list|B|Cod|15|В|9|
|161|Decorators, context managers|B|Cod|10|С|9|
|162|Mutable defaults; deep copy|B|Cod|5|С|9|
|163|GIL: threads vs processes vs asyncio|B|Cod|10|С|9|
|164|pytest для трансформации|B|Cod|10|С|9|
|165|Исключения и логирование|B|Cod|10|С|9|
|166|Sessionize на Python|B|Cod|10|С|10|
|167|LRU cache|B|Cod|5|С|10|
|168|Rotation строки|B|Cod|5|С|10|
|169|Пропуски в последовательности|B|Cod|5|С|10|
|170|Topological sort|B|Cod|10|С|10|
|171|Binary search|B|Cod|5|С|10|
|172|Top-K на потоке|B|Cod|5|С|10|
|173*|Token bucket|B|Cod|<5|Н|10|
|174|Hash join списков dict|B|Cod|10|С|10|
|175|GROUP BY без pandas|B|Cod|5|С|10|
|176|pyarrow/Parquet, dtypes|B|Cod|5|С|10|
|177|pydantic/dataclasses для схем|B|Cod|5|С|10|
|178|Память pandas; polars|B|Cod|<5|С|10|
|179*|Простой DAG executor|B|Cod|5|Н|10|
|180|Обход дерева (наследование)|B|Cod|<5|С|10|
|181*|Consistent hashing|S|Cod|<5|Н|10|
|182|AI-раунд: multi-file код с ассистентом|B|Cod|5|С|10|
|183|Scala для Spark|B|Cod|<5|С|10|
|184*|uv/poetry, Docker|B|Cod|<5|Н|10|
|185|Bash: grep, cron|B|Cod|5|С|10|

### P4 Spark batch
|№|Вопрос|Ур|Эт|P%|Ув|Д|
|---|---|---|---|---|---|---|
|186|Медленный Spark job: подход через UI|B|DD|35|В|11|
|187|Data skew: salting, AQE, broadcast|B|DD|35|В|11|
|188|Narrow vs wide, shuffle|B|DD|25|В|11|
|189|Broadcast vs sort-merge vs hash join|B|DD|25|В|11|
|190|Lazy evaluation; actions|B|DD|20|В|11|
|191|Job/stage/task/DAG|B|DD|20|В|11|
|192|repartition vs coalesce|B|DD|20|В|11|
|193|Partitioning vs bucketing|B|DD|20|В|11|
|194|cache/persist: когда вредит|B|DD|15|В|11|
|195|RDD vs DataFrame vs Dataset|B|DD|15|В|11|
|196|Catalyst и Tungsten|B|DD|15|В|11|
|197|AQE|B|DD|15|В|11|
|198|Small files|B|DD|15|В|11|
|199|Память executor; OOM|B|DD|15|С|11|
|200|shuffle.partitions|B|DD|10|С|11|
|201|Driver vs executor, deploy modes|B|DD|10|С|11|
|202|Pushdown и pruning в Parquet|B|DD|10|С|11|
|203|Join 1TB × 1TB|S|DD|10|С|11|
|204|UDF vs built-in; pandas UDF|B|DD|10|С|12|
|205|Window в PySpark|B|DD|10|С|12|
|206|mergeSchema при чтении|B|DD|5|С|12|
|207|Dynamic partition overwrite|B|DD|10|С|12|
|208|Инкрементальная обработка|B|DD|10|С|12|
|209|Physical plan, Exchange|B|DD|10|С|12|
|210|Sizing executors|B|DD|10|С|12|
|211|Speculative execution|B|DD|5|С|12|
|212|Spill to disk|B|DD|5|С|12|
|213|Dynamic allocation|B|DD|5|С|12|
|214|Bad records, PERMISSIVE|B|DD|5|С|12|
|215|PySpark: top-N в группе|B|Cod|10|С|12|
|216|PySpark: null-safe join|B|Cod|10|С|12|
|217|PySpark: explode JSON|B|Cod|5|С|12|
|218|Spark vs MapReduce|B|DD|5|С|12|
|219|K8s vs YARN vs Databricks|B|DD|5|С|12|
|220|Checkpoint vs cache|B|DD|5|С|12|
|221|Accumulators, broadcast vars|B|DD|5|С|12|
|222|Spark SQL vs DataFrame: один план?|B|DD|5|С|13|
|223|Delta MERGE, Z-order|B|DD|5|С|13|
|224*|Photon, векторизация|B|DD|<5|Н|13|
|225*|Spark 4, Spark Connect|B|DD|<5|Н|13|
|226*|Глобальная сортировка|B|DD|<5|Н|13|
|227|approx_count_distinct|B|DD|5|С|13|
|228|Случайный cartesian join|B|DD|5|С|13|
|229*|FetchFailed: причины|B|DD|5|Н|13|
|230|GC tuning|B|DD|<5|С|13|
|231|Data locality|B|DD|<5|С|13|
|232|Parquet vs ORC vs Avro vs JSON vs CSV|B|DD|20|В|13|
|233|Кодеки, splittability|B|DD|5|С|13|
|234|Spark vs Trino vs Flink batch|B|DD|5|С|13|
|235*|DuckDB/Polars vs Spark|B|DD|5|Н|13|
|236|MapReduce|B|Scr|<5|С|13|
|237|CAP, consistency|B|DD|10|С|13|
|238|Hive metastore; external tables|B|DD|5|С|13|
|239|Стоимость job; spot|B|DD|5|С|13|
|240|Тесты Spark-кода|B|DD|5|С|13|

### P9 Data system design
|№|Вопрос|Ур|Эт|P%|Ув|Д|
|---|---|---|---|---|---|---|
|251|Daily batch ETL из API/DB в lake|B|SD|25|В|15|
|252|Clickstream 100K ev/s, доступно через 5 мин|B|SD|25|В|15|
|253|Идемпотентность pipelines|B|SD|25|В|15|
|254|Backfill за 90 дней без дублей|B|SD|20|В|15|
|255|Batch vs streaming; Lambda vs Kappa|B|SD|20|В|15|
|256|Late data в incremental batch|B|SD|20|В|15|
|257|Warehouse vs lake vs lakehouse|B|SD|20|В|15|
|258|Real-time dashboard меньше минуты|B|SD|15|С|15|
|259|CDC (Debezium) в warehouse|B|SD|15|В|15|
|260|Data platform v1 за 90 дней|St|SD|10|С|15|
|261|Ride-sharing события, surge|B|SD|10|С|15|
|262|Атрибуция рекламы|B|SD|10|С|15|
|263|Нерегулярные CSV по SFTP|B|SD|10|С|15|
|264|Upstream сменил схему без предупреждения|B|SD|15|В|15|
|265|Dedup событий на масштабе|B|SD|10|С|15|
|266|10B событий в день: оценки|B|SD|10|С|16|
|267|Хранение и аналитика логов|B|SD|10|С|16|
|268|Data-часть A/B-платформы|B|SD|10|С|16|
|269|Агрегаты в продукт с низкой latency|B|SD|5|С|16|
|270|Multi-region, data residency|St|SD|5|С|16|
|271|Миграция Hadoop/DWH в lakehouse|St|SD|10|С|16|
|272|Платформа для микросервисов|B|SD|10|С|16|
|273|Top-K трендов real-time + batch|B|SD|10|С|16|
|274|Fraud detection pipeline|B|SD|5|С|16|
|275|IoT-телеметрия|B|SD|5|С|16|
|276|GDPR-удаление через lake|B|SD|10|С|16|
|277|Мониторинг и SLA pipelines|B|SD|10|С|16|
|278*|Поисковая индексация|B|SD|<5|Н|16|
|279*|Обмен данными с партнёрами|B|SD|<5|Н|16|
|280|Данные для рекомендаций|B|SD|5|С|16|
|281|Экономичный clickstream|B|SD|10|С|17|
|282|Druid/Pinot/ClickHouse vs warehouse|B|SD|5|С|17|
|283*|Счётчики на пользователя|B|SD|5|Н|17|
|284|Сверка заказов и платежей|B|SD|5|С|17|
|285*|Geo-pipeline ETA|B|SD|<5|Н|17|
|286|Первые вопросы: SLA, freshness, volume|B|SD|20|В|17|
|287|Exactly-once: replay + idempotent sink|B|SD|15|В|17|
|288|Row vs columnar vs KV vs OLAP|B|SD|10|С|17|
|289|Партиции таблиц на несколько TB|B|SD|10|С|17|
|290|Hot keys/partitions|B|SD|5|С|17|
|291|DR, replay из raw-слоя|B|SD|10|С|17|
|292|Версионирование и аудит|B|SD|5|С|17|
|293|Throttling при backfill|B|SD|5|С|17|
|294*|Сервис каталога и lineage|St|SD|<5|Н|17|
|295|Latency vs cost vs correctness|B|SD|15|В|17|

### P7 Оркестрация, dbt, CI/CD
|№|Вопрос|Ур|Эт|P%|Ув|Д|
|---|---|---|---|---|---|---|
|296|Идемпотентные задачи на logical date|B|DD|20|В|18|
|297|Catchup vs backfill|B|DD|15|В|18|
|298|Архитектура Airflow|B|DD|15|В|18|
|299|Executors|B|DD|10|С|18|
|300|Retries, SLA, алерты|B|DD|10|С|18|
|301|XCom и ограничения|B|DD|10|С|18|
|302|Sensors, deferrable|B|DD|5|С|18|
|303|Cross-DAG, Datasets|B|DD|10|С|18|
|304|Dynamic task mapping|B|DD|5|С|18|
|305|Top-level код в DAG|B|DD|5|С|18|
|306|dbt: models, ref, sources|B|DD|15|В|18|
|307|dbt materializations|B|DD|15|В|18|
|308|dbt incremental и late data|B|DD|10|С|18|
|309|dbt tests, contracts|B|DD|10|С|18|
|310|dbt snapshots|B|DD|10|С|18|
|311|CI/CD для данных, slim CI|B|DD|15|С|18|
|312|Unit/integration/data тесты|B|DD|15|С|18|
|313|Airflow vs Dagster vs Prefect|B|DD|10|С|18|
|314|Секреты|B|DD|5|С|18|
|315|Pools, concurrency|B|DD|5|С|18|
|316|Trigger rules|B|DD|5|С|19|
|317|Падение в 3 ночи: runbook|B|Beh|10|С|19|
|318|Деплой DAG, версии|B|DD|5|С|19|
|319|Terraform|B|DD|5|С|19|
|320|Write-audit-publish, blue-green|B|DD|5|С|19|
|321*|dbt из Airflow (Cosmos)|B|DD|<5|Н|19|
|322|Dagster assets|B|DD|<5|С|19|
|323|1000+ DAG|S|DD|5|С|19|
|324|Event- vs schedule-driven|B|DD|10|С|19|
|325|Задержки upstream|B|DD|5|С|19|
|326|Jinja SQL|B|DD|5|С|19|
|327|dbt macros|B|DD|<5|С|19|
|328|dbt на 500+ моделей|St|DD|5|С|19|
|329*|Code review SQL/dbt|S|DD|5|Н|19|
|330|Откат деплоя с неверными данными|B|DD|10|С|19|
|331*|Versioned datasets|B|DD|<5|Н|19|
|332|Data intervals, таймзоны, DST|B|DD|5|С|19|
|333|K8s для data-задач|B|DD|5|С|19|
|334|Docker для локальной разработки|B|DD|5|С|19|
|335|Мониторинг оркестратора|B|DD|<5|С|19|

### P5 Streaming
|№|Вопрос|Ур|Эт|P%|Ув|Д|
|---|---|---|---|---|---|---|
|336|Event time vs processing time|B|DD|15|В|20|
|337|Watermarks и late data|B|DD|15|В|20|
|338|Delivery semantics; end-to-end EOS|B|DD|15|В|20|
|339|Kafka: partitions, offsets, groups|B|DD|15|В|20|
|340|Порядок; partition key|B|DD|10|В|20|
|341|Tumbling/sliding/session окна|B|DD|10|В|20|
|342|Consumer lag|B|DD|10|С|20|
|343|Idempotent producer, транзакции|B|DD|10|В|20|
|344|ISR, acks|B|DD|5|С|20|
|345|Flink vs Spark SS vs Kafka Streams|B|DD|10|В|20|
|346|State: RocksDB, checkpoints|B|DD|10|В|20|
|347|Dedup с ограниченным state|B|DD|10|С|20|
|348|Stream-stream/table join|B|DD|5|С|20|
|349|Schema Registry, compatibility|B|DD|10|С|20|
|350|Backpressure|B|DD|5|С|20|
|351|Rebalancing, число partitions|B|DD|5|С|20|
|352|DLQ, poison messages|B|DD|10|С|20|
|353|Retention, compaction|B|DD|5|С|20|
|354|Spark SS: output modes|B|DD|5|С|20|
|355|Savepoint, апгрейд stateful job|B|DD|5|С|20|
|356|Watermark в цифрах (fraud)|S|DD|5|С|21|
|357|Replay в Kappa|B|DD|5|С|21|
|358|Debezium: порядок, deletes|B|DD|10|С|21|
|359|Kinesis/PubSub vs Kafka|B|DD|5|С|21|
|360|Streaming в Iceberg: small files|B|DD|5|С|21|
|361|Real-time serving|B|DD|5|С|21|
|362|EOS во внешнюю БД|B|DD|5|С|21|
|363*|Out-of-order в session windows|B|DD|5|Н|21|
|364|Мониторинг потока|B|DD|5|С|21|
|365*|Idle partitions и watermark|B|DD|<5|Н|21|
|366|Kafka vs RabbitMQ/SQS|B|DD|5|С|22|
|367*|Outbox pattern|B|DD|<5|Н|22|
|368|Flink SQL|B|DD|<5|С|22|
|369*|Temporal join с SCD|B|DD|<5|Н|22|
|370*|Tiered storage, KRaft|B|DD|<5|Н|22|
|371|Partitions для 12 MB/s|B|DD|5|С|22|
|372|Смена схемы без простоя|B|DD|5|С|22|
|373|Microbatch vs continuous|B|DD|5|С|22|
|374*|State TTL при рестартах|B|DD|<5|Н|22|
|375|Real-time ML features|B|DD|<5|С|22|
|376*|Event sourcing vs CDC|B|DD|<5|Н|22|
|377|ACL, SASL/TLS|B|DD|<5|С|22|
|378*|Глобальный порядок|B|DD|<5|Н|22|
|379*|Стоимость always-on|St|DD|<5|Н|22|
|380*|Тесты streaming|B|DD|<5|Н|22|

### P8 DQ, governance, security, cost
|№|Вопрос|Ур|Эт|P%|Ув|Д|
|---|---|---|---|---|---|---|
|381|Фреймворк DQ: freshness, volume, schema|B|SD|25|В|23|
|382|Дубли: root cause|B|DD|15|В|23|
|383|Data contracts с upstream|B|SD|15|В|23|
|384|PII: masking, tokenization|B|SD|15|В|23|
|385|Erasure при time travel|B|SD|10|В|23|
|386|Data lineage|B|DD|10|В|23|
|387|GE, Soda, Monte Carlo|B|DD|10|С|23|
|388|SLA/SLO свежести|B|DD|10|С|23|
|389|−30% стоимости warehouse за квартал|St|SD|10|С|23|
|390|Счёт +60%: расследование|S|SD|10|С|23|
|391|RBAC/ABAC, row/column security|B|DD|10|С|23|
|392|Data catalog|B|DD|5|С|23|
|393|Ownership, stewardship|St|SD|5|С|23|
|394|Сверка: counts, checksums|B|DD|10|С|23|
|395|Аномалии метрик|B|DD|5|С|23|
|396|Data incidents, postmortem|B|Beh|10|С|24|
|397|Quarantine плохих строк|B|DD|10|С|24|
|398|Аудит доступа к PII|B|DD|5|С|24|
|399|Шифрование, KMS|B|DD|5|С|24|
|400*|SOC2/HIPAA/UAE PDPL|B|DD|<5|Н|24|
|401|Почему запрос дорогой|B|DD|10|С|24|
|402|Tiering, lifecycle|B|DD|5|С|24|
|403|Spot для batch|B|DD|5|С|24|
|404|Showback vs chargeback|St|DD|<5|С|24|
|405|Dry-run, quotas|B|DD|5|С|24|
|406|Материализовать или нет|B|DD|5|С|24|
|407*|KPI качества данных|St|Beh|5|Н|24|
|408|Circuit breaker|B|DD|5|С|24|
|409|Write-audit-publish в DQ|B|DD|5|С|24|
|410|Federated governance|St|SD|5|С|24|
|411|Unity/Polaris/Glue|B|DD|5|С|25|
|412|Credentials|B|DD|5|С|25|
|413|VPC, private endpoints|B|DD|<5|С|25|
|414|Retention policies|B|DD|5|С|25|
|415*|PII в dev/test|B|DD|<5|Н|25|
|416|SLA с потребителями|S|Beh|5|С|25|
|417|Два дашборда расходятся|B|DD|10|С|25|
|418|Certified datasets|B|DD|5|С|25|
|419|Стоимость streaming vs batch|B|SD|5|С|25|
|420*|Unit economics данных|St|SD|<5|Н|25|
|421|Цены Snowflake/BQ/Databricks|B|DD|5|С|25|
|422|Drift ML features|B|DD|<5|С|25|
|423|Кто владеет DQ|St|Beh|5|С|25|
|424*|k-anonymity, DP|B|DD|<5|Н|25|
|425*|Автоклассификация PII|B|DD|<5|Н|25|

### P6 Lakehouse
|№|Вопрос|Ур|Эт|P%|Ув|Д|
|---|---|---|---|---|---|---|
|426|Как table format даёт ACID|B|DD|15|В|26|
|427|Iceberg vs Delta vs Hudi|B|DD|10|В|26|
|428|Слои метаданных Iceberg|B|DD|10|В|26|
|429|Time travel|B|DD|10|В|26|
|430|Schema evolution без перезаписи|B|DD|10|В|26|
|431|Hidden/partition evolution|B|DD|5|С|26|
|432|Compaction, expiry, VACUUM|B|DD|10|В|26|
|433|MoR vs CoW|B|DD|5|С|26|
|434|Optimistic concurrency|B|DD|5|С|26|
|435|Z-order, liquid clustering|B|DD|5|С|26|
|436|Внутри Parquet|B|DD|10|С|26|
|437|Каталоги: HMS, REST, Polaris|B|DD|5|С|26|
|438|Hive → Iceberg|B|DD|5|С|26|
|439*|Deletion vectors v3|B|DD|<5|Н|26|
|440|Trino/Snowflake над Iceberg|B|DD|5|С|26|
|441|Object storage: стоимость запросов|B|DD|5|С|26|
|442|Контракты слоёв medallion|B|DD|10|С|26|
|443|Snowflake: micro-partitions|B|DD|10|С|26|
|444|BigQuery: slots|B|DD|5|С|26|
|445|Redshift: dist/sort keys|B|DD|5|С|26|
|446|ClickHouse vs Greenplum vs Postgres|B|DD|5|С|27|
|447|Layout data lake|B|DD|5|С|27|
|448|Почему не просто Parquet|B|DD|5|С|27|
|449*|Branches/tags|B|DD|<5|Н|27|
|450*|UniForm|B|DD|<5|Н|27|
|451|Iceberg на 10 PB|St|SD|5|С|27|
|452|Распределённый запрос в MPP|B|DD|5|С|27|
|453|Data skipping, bloom filters|B|DD|5|С|27|
|454|Federation vs ELT|B|SD|5|С|27|
|455|Batch + streaming в одну таблицу|B|DD|<5|С|27|
|456*|Раздувание метаданных|B|DD|<5|Н|27|
|457*|Владелец maintenance|St|DD|<5|Н|27|
|458|Vendor lock-in|St|SD|5|С|27|
|459*|DuckDB для lakehouse|B|DD|<5|Н|27|
|460|Delta log, checkpoints|B|DD|5|С|27|
|461|Restore после плохой записи|B|DD|5|С|27|
|462*|Multi-engine governance|St|DD|<5|Н|27|
|463|Hudi timeline|B|DD|<5|С|27|
|464|HDFS vs object storage|B|DD|5|С|27|
|465|Как не допустить data swamp|B|DD|<5|С|27|

### P10 ML/AI/LLM
|№|Вопрос|Ур|Эт|P%|Ув|Д|
|---|---|---|---|---|---|---|
|476|RAG-pipeline end-to-end|B|SD|5|С|29|
|477|Feature store, point-in-time|B|DD|5|С|29|
|478|Leakage в training data|B|DD|5|С|29|
|479|pgvector vs dedicated; HNSW vs IVF|B|DD|5|С|29|
|480|Re-embedding при смене модели|B|DD|5|С|29|
|481|Поддержка DS: features, данные|B|Beh|10|С|29|
|482*|Данные для fine-tuning|B|DD|<5|Н|29|
|483|LLM eval: golden datasets|B|DD|<5|С|29|
|484|PDF и неструктурированные данные|B|DD|<5|С|29|
|485|ACL в vector search|B|DD|<5|С|29|
|486*|Hybrid search|B|DD|<5|Н|29|
|487|Stale embeddings|B|DD|<5|С|29|
|488|Drift, feedback loops|B|DD|5|С|29|
|489|LLM внутри pipeline: cost|B|Cod|5|С|29|
|490*|AI-агенты: governance|St|SD|<5|Н|29|
|491|Batch inference|B|SD|<5|С|30|
|492|Model registry|B|DD|5|С|30|
|493*|Загрузка данных в GPU|B|DD|<5|Н|30|
|494|Real-time рекомендации|B|DD|<5|С|30|
|495*|Text-to-SQL: риски|B|DD|<5|Н|30|
|496|Как используете AI-инструменты в работе|B|Beh|10|С|30|
|497*|Pipelines разметки|B|DD|<5|Н|30|
|498|Chunking|B|DD|<5|С|30|
|499*|Стоимость LLM API|B|DD|<5|Н|30|
|500*|DQ для AI|B|DD|<5|Н|30|

### P11 Behavioral и Staff
|№|Вопрос|Ур|Эт|P%|Ув|Д|
|---|---|---|---|---|---|---|
|126|Расскажите о себе|B|Scr|90|В|7|
|127|Самый сложный проект (deep dive)|B|Beh|70|В|7|
|128|Инцидент в production|B|Beh|50|В|7|
|129|Конфликт|B|Beh|40|В|7|
|130|Почему мы|B|Scr|50|В|7|
|131|Провал и выводы|B|Beh|35|В|7|
|132|Дедлайн, приоритизация|B|Beh|30|В|7|
|133|Неясные требования|B|Beh|30|В|7|
|134|DQ-проблема дошла до бизнеса|B|Beh|25|В|7|
|135|Влияние без власти|B|Beh|25|В|7|
|136|Менторство|B|Beh|20|В|7|
|137|Customer obsession|B|Beh|20|В|7|
|138|Dive deep: root cause|B|Beh|20|В|7|
|139|Disagree and commit|B|Beh|15|С|7|
|140|Подняли стандарты|B|Beh|15|С|7|
|141|Отказ стейкхолдеру|B|Beh|10|С|7|
|142|Результат при малых ресурсах|B|Beh|10|С|7|
|143|Ваши вопросы к нам|B|Scr|60|В|7|
|144|Зарплата, notice period|B|Scr|50|В|7|
|145|Объяснить нетехническому человеку|B|Beh|15|С|7|
|241|Самая крупная система: объёмы, SLA|B|Beh|30|В|14|
|242|Решение при неполной информации|B|Beh|20|В|14|
|243|Техдолг vs фичи|B|Beh|15|С|14|
|244|Ревью и стандарты|S|Beh|15|С|14|
|245|Ownership чужой проблемы|B|Beh|15|С|14|
|246|Изменили мнение из-за данных|B|Beh|10|С|14|
|247|Bias for action|B|Beh|10|С|14|
|248|Доверие новой команды|B|Beh|10|С|14|
|249|On-call|B|Beh|5|С|14|
|250|Спор об определении метрики|B|Beh|15|В|14|
|466|Стратегия для нескольких команд|St|Beh|15|С|28|
|467|Крупная миграция: риски, rollback|St|Beh|20|В|28|
|468|Build vs buy|St|Beh|15|В|28|
|469|Спор между командами без власти|St|Beh|15|В|28|
|470|Бизнес-эффект платформы|St|Beh|10|С|28|
|471|Неверное решение на уровне org|St|Beh|10|С|28|
|472|Рост инженеров вне своей команды|St|Beh|10|С|28|
|473|Roadmap при конкурирующих стейкхолдерах|St|Beh|10|С|28|
|474|Вывод legacy из эксплуатации|St|Beh|5|С|28|
|475|RFC/ADR: продвижение решений|St|Beh|10|С|28|

## Ограничения
- Публичных измерений вероятности вопроса нет. Вендорские цифры не сходятся: meetassist пишет «ETL/ELT & data pipelines 72% of interviews… SQL 33%», DataDriven — около 85% циклов с SQL. Разница в единице измерения (одно интервью против цикла) и в выборке.
- Официальный гайд Meta я прочитал только в старой неофициальной копии; страница Amazon рассчитана на выпускников; формат Databricks известен из вторичных источников. DE-отчётов по Careem, Talabat, noon, G42, Emirates за 2024–2026 нет.
- Раунд с AI-ассистентом подтверждён для SWE в Meta («No outside AI tools or assistance are authorized»), для DE — нет. Уточните формат у рекрутера.
- После первых реальных интервью пересчитайте приоритеты.