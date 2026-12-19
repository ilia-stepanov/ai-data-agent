# 500 вопросов для Senior/Staff AI Engineer: вероятности, 10 проектов и план на 30 дней

Главный вывод: на Senior/Staff AI Engineer исход интервью решают не тонкости устройства трансформера. Его решают четыре вещи: AI system design (RAG, агенты, evals, баланс стоимости, задержки и качества), project deep dive и behavioral, обычный coding (включая раунды с AI-ассистентом) и умение доказывать качество системы через evals. Поэтому план начинается с production RAG, evals и историй, а теорию LLM и inference ставит на вторую половину месяца.

## TL;DR
- Почти в каждом цикле будут behavioral-вопросы и разбор вашего проекта (85–95%), хотя бы один coding-раунд (~90%) и AI system design (~85%). Чаще всего встречаются задания «объясни RAG», «оцени LLM-систему», «борьба с галлюцинациями» и «спроектируй RAG/support-бота»: каждое примерно в 50–80% циклов.
- Все 500 вопросов разложены по 10 проектам, которые реально строятся за месяц: RAG → Evals → Agent → Gateway/Safety → Coding → LLM-фундамент → Inference → Fine-tuning → System design → Staff-истории. План на 30 дней идёт по убыванию вероятности и включает 4 mock-интервью и полный mock-loop.
- Вероятности — экспертные оценки, а не измеренная статистика: публичные выборки малы и собраны продавцами курсов подготовки. Больше всего доверия оценкам для behavioral, RAG, evals и system design.

## Допущения
Международный рынок, удалённые позиции, интервью на английском. У кандидата сильный опыт разработки. На подготовку уходит 3–4 часа в день: «Мин» ≈2 ч, «Доп» 1–2 ч. Чтобы сжать план, делайте только «Мин».

## Как устроены интервью и чем отличается Staff
**Типовой цикл 2025–2026.** Он состоит из recruiter screen, технического скрина (теория LLM и короткая задача на Python), coding-раунда(ов), AI/LLM system design, project deep dive, behavioral/hiring manager и иногда take-home с защитой. AI Engineering Field Guide Алексея Григорьева описывает 7 типовых шагов по 1600+ вакансиям и отчётам кандидатов. Отдельным раундом теория идёт редко: обычно она вплетена в разговор с hiring manager и в system design.
- **OpenAI.** В официальном OpenAI Interview Guide сказано: «typically, our candidates go through 4–6 hours of final interviews with 4–6 people over 1–2 days». Финал по умолчанию виртуальный, решение приходит примерно через неделю. В engineering-раундах оценивают дизайн решения, качество кода, производительность и покрытие тестами. AI-инструменты разрешены в одних форматах и запрещены в других.
- **Anthropic.** Документ «Guidance on Candidates' AI Usage» от 10 июля 2025 года говорит о живых интервью так: «This is all you – no AI assistance unless we indicate otherwise». Есть исключение: в take-home по performance engineering AI явно разрешён. Об этом Tristan Hume написал в январе 2026 года в статье «Designing AI-resistant technical evaluations».
- **Meta.** Первой о новом формате написала 404 Media 29 июля 2025 года, и Meta подтвердила его Business Insider. С октября 2025 года один из coding-раундов идёт с AI-ассистентом в CoderPad: 60 минут, многофайловый проект, фазы «баг → фича → оптимизация». На странице найма Meta сказано «Candidates are expected to use this AI assistant»; внешние AI-инструменты при этом запрещены. Оценивают, как кандидат направляет AI, проверяет его результат и объясняет код.
- **Различия по типам компаний.** Frontier labs дают больше классического coding и ML-coding. По данным Land the Lab, лишь 26 из 137 зафиксированных вопросов OpenAI касались AI, и 60% дизайн-вопросов OpenAI — классический system design. У Anthropic AI-вопросов в дизайне 71%. AI-стартапы делают ставку на take-home (агент или RAG) и прикладной дизайн. Big tech — это DSA плюс AI-assisted coding плюс LLM design. Enterprise — теория RAG и агентов, интеграции, PII.
- **Senior vs Staff.** Раунды обычно те же, меняется планка ответа. Staff показывает масштаб на несколько команд, решения на годы, результат через других людей, build-vs-buy и стоимость. Типичная неудача — ответить на всё уровнем Senior и получить оффер на уровень ниже (down-leveling). На Staff чаще бывают презентация проекта, второй дизайн-раунд (платформа, а не фича) и более длинный behavioral.

## Методика расчёта вероятности
Вероятность P — это шанс, что вопрос или его близкий вариант прозвучит хотя бы раз за полный цикл. Модель:

P ≈ P(раунд) × P(тема | раунд) × P(вариант | тема)

Затем делается поправка на сигналы. Отчёты кандидатов и официальные гайды весят ×2, банки вопросов с источниками и практики (Hamel Husain, Chip Huyen) ×1, SEO-списки ×0.5. Материалам 2025–2026 годов даётся больший вес.

**Базовые P раундов** для AI Engineer уровня Senior+:
- behavioral/HM ~95%;
- deep dive ~85%;
- ≥1 coding ~90%;
- AI system design ~85%;
- теория LLM/ML ~75%;
- классический system design ~40%;
- take-home ~35%;
- ML-coding с нуля ~30%, в labs до ~60%;
- AI-assisted coding ~30%.

Частоту тем калибруют три вида данных:
- **Вакансии.** Field Guide по 6964 вакансиям за январь–август 2026: агенты 41.6%, RAG 39.8%, Python 70.8%. Исследование aijobprep по 198 компаниям: evals встречаются у 68% компаний, RAG у 40%.
- **Банки вопросов.** LLM Dojo собрал 492 вопроса: foundations 79, inference 60, prompt и context 57, evaluation 40, agents 36, production 36, retrieval 30.
- **Отчёты по компаниям.** LeetML для OpenAI: transformer bug-fix в 12 отчётах; из 14 ML-дизайн-отчётов в 8 был RAG или enterprise search.

**Уверенность:**
- H — высокая: несколько независимых отчётов или гайдов;
- M — средняя: банки вопросов и единичные отчёты;
- L — низкая: экстраполяция.

Знак * после вопроса означает логичное расширение темы без прямого источника (около 30 вопросов), все остальные встречаются хотя бы в одном источнике.

**Как читать числа.** P не складываются. Сумма P ≈ ожидаемое число попаданий, примерно 60–80 близких вопросов за цикл. Для frontier labs поднимайте ML-coding и inference в 1.5–2 раза, для enterprise — RAG, безопасность и PII. Для Staff вопросы с уровнем St поднимайте примерно в 1.5 раза.

**Коды в таблицах.**
- Тема: RAG; LLM — фундамент; PRM — prompt/context; AGT — агенты; EVL — evals; INF — inference; FT — fine-tuning; ML — классический ML/DL/статистика; OPS — LLMOps; SEC — безопасность; SD — дизайн; MM — multimodal/voice; BE — backend; DE — data engineering; CD — coding; BH — behavioral; DD — deep dive.
- Раунд: TS — теория/скрин; SD — дизайн; CD — coding; ML — ML-coding; DD — deep dive; BH — behavioral/HM; TH — take-home.
- Уровень: B — оба; S — Senior; St — Staff.

## Топ-50 вопросов по вероятности
Номер вопроса и P в процентах:

- **80–95%:** 451 Tell me about yourself (95) · 452 Why this company/AI (90) · 486 Questions for us (90) · 453 AI project end-to-end (85) · 1 Explain RAG (80) · 487 Salary (80).
- **55–65%:**
  - 166 Evaluate an LLM app (65)
  - 174 Hallucinations (60) · 411 LeetCode medium (60) · 454 Hardest project (60) · 460 Conflict (60) · 461 Failure (60)
  - 2 Design RAG over docs (55) · 4 Chunking (55) · 61 How LLMs work (55) · 116 Agentic (55) · 266 Fine-tune vs RAG (55) · 456 Why this approach (55) · 466 Influence (St, 55)
- **50%:** 16 No-context hallucination · 17 RAG failures · 62 Transformer · 71 Temperature/top-p · 216 Latency · 455 Your role · 457 What went wrong · 463 Ambiguity.
- **45%:** 6 BM25 vs vector · 19 Retrieval metrics · 63 Self-attention · 74 Context window · 83 Why hallucinate · 95 Prompt techniques · 117 Agent components · 118 Function calling · 167 LLM metrics · 170 LLM-as-judge · 336 Prompt injection · 366 Support bot · 458 Business impact · 462 Disagree & commit · 467 Strategy (St) · 468 Cross-team (St).
- **40%:** 7 Hybrid search · 40 RAG trade-offs · 75 KV cache · 120 When not an agent · 168 Golden set · 337 Injection defense · 389 Classic SD.

## Проекты и вопросы

### P1. Production RAG over company docs (№1–60)
- **Цель:** RAG с цитатами, гибридным поиском, rerank и измеримым качеством.
- **Стек:** Python, FastAPI, pgvector или Qdrant, BM25, cross-encoder, Langfuse.
- **Этапы:** ingest/chunk → hybrid + rerank → golden set и метрики → разбор ошибок.
- **Готово, когда:** recall@5 и faithfulness посчитаны, проведён разбор 20 ошибок.

|№|Вопрос|Тема|Раунд|Уровень|%|Уверенность|
|-|-|-|-|-|-|-|
|1|Explain RAG end-to-end; when to use it|RAG|TS|B|80|H|
|2|Design a RAG system over internal company docs|SD|SD|B|55|H|
|3|Why RAG instead of stuffing a long context window?|RAG|TS|B|35|M|
|4|Chunking strategies and chunk-size trade-offs|RAG|TS|B|55|H|
|5|Process huge PDFs with tables, scans, layout|RAG|SD|B|35|H|
|6|Keyword (BM25) vs vector search: when each|RAG|TS|B|45|H|
|7|Hybrid search; fusing scores (RRF)|RAG|TS|B|40|H|
|8|What a cross-encoder reranker adds, at what cost|RAG|TS|B|40|H|
|9|Bi-encoder vs cross-encoder|RAG|TS|B|25|M|
|10|How to choose an embedding model|RAG|TS|B|35|M|
|11|Cosine vs dot product vs L2; normalization|RAG|TS|B|25|M|
|12|ANN indexes: HNSW, IVF, PQ|RAG|TS|B|30|M|
|13|Dedicated vector DB vs pgvector/Elastic|RAG|SD|B|30|M|
|14|Metadata filters, multi-tenancy, ACL in retrieval|RAG|SD|B|35|M|
|15|Citations and source attribution|RAG|SD|B|35|H|
|16|Model hallucinates when context lacks the answer|RAG|TS|B|50|H|
|17|Common RAG failure points and debugging|RAG|TS|B|50|H|
|18|Retriever or generator problem: how to tell|RAG|TS|B|40|H|
|19|Retrieval metrics: recall@k, MRR, nDCG|EVL|TS|B|45|H|
|20|Faithfulness vs answer relevance vs context precision|EVL|TS|B|35|M|
|21|Query rewriting, HyDE, multi-query|RAG|TS|B|25|H|
|22|Scale RAG to 10M+ documents|RAG|SD|B|35|H|
|23|Index freshness: updates, deletes, re-embedding|RAG|SD|B|30|M|
|24|Embedding model migration without downtime*|RAG|SD|St|15|L|
|25|Lost-in-the-middle and context ordering|RAG|TS|B|25|H|
|26|How many chunks; token budget for context|RAG|TS|B|25|M|
|27|Semantic caching|OPS|TS|B|30|H|
|28|Agentic RAG: retrieval as a tool|RAG|TS|B|30|M|
|29|GraphRAG / knowledge graphs: when worth it|RAG|TS|B|20|M|
|30|Multi-hop questions across documents|RAG|SD|B|20|M|
|31|Contextual retrieval, parent-child, late chunking|RAG|TS|B|15|M|
|32|ColBERT / late interaction trade-offs*|RAG|TS|St|8|L|
|33|Fine-tuning the embedder for a domain|RAG|TS|B|15|M|
|34|Structured data: text-to-SQL vs RAG|RAG|SD|B|20|M|
|35|RAG over code repositories*|RAG|SD|B|12|L|
|36|Conversational RAG: follow-ups, history condensation|RAG|SD|B|20|M|
|37|Detecting unanswerable questions; abstention|RAG|TS|B|25|H|
|38|Latency budget of a RAG request|RAG|SD|B|30|M|
|39|Cost per RAG query and how to cut it|OPS|SD|B|30|M|
|40|Key trade-offs when designing RAG|RAG|SD|B|40|H|
|41|Prompt template for grounded answers|RAG|TS|B|25|M|
|42|Near-duplicate documents in the index*|RAG|TS|B|10|L|
|43|PII/permission leakage via retrieval|SEC|SD|B|25|M|
|44|Multilingual retrieval*|RAG|TS|B|10|L|
|45|Embedding dims, Matryoshka, vector quantization|RAG|TS|B|15|M|
|46|Storage math: 100M × 1024-d float32 vectors|RAG|SD|B|15|H|
|47|Sparse embeddings (SPLADE) vs BM25*|RAG|TS|St|8|L|
|48|Building a golden Q&A set for RAG|EVL|TS|B|35|H|
|49|Synthetic questions for retrieval eval|EVL|TS|B|20|M|
|50|RAG confidently wrong in prod: triage plan|RAG|TS|B|35|H|
|51|Live-code a minimal RAG pipeline|CD|ML|B|25|H|
|52|Cosine kNN search in NumPy|CD|ML|B|25|H|
|53|BM25 scoring from scratch*|CD|ML|B|8|L|
|54|Chunker with overlap|CD|ML|B|15|M|
|55|RAG over spreadsheets/tabular files*|RAG|SD|B|8|L|
|56|Image/table retrieval (multimodal RAG)|MM|SD|B|12|M|
|57|Time-aware retrieval: recency, versioned docs|RAG|SD|B|12|M|
|58|Syncing document ACLs into the index*|SD|SD|St|10|L|
|59|Measuring business impact of RAG|EVL|DD|B|20|M|
|60|Build vs buy a RAG platform|SD|SD|St|20|M|

### P2. LLM foundations lab + prompt/context engineering (№61–115)
- **Цель:** объяснять и кодить ядро LLM.
- **Стек:** PyTorch, NumPy, tiktoken.
- **Этапы:** теория → attention, MHA, sampling и KV-cache с нуля → MoE, GQA и reasoning → structured outputs и prompt caching.
- **Готово, когда:** ноутбук с тестами готов, а любую тему вы объясняете за 2 минуты.

|№|Вопрос|Тема|Раунд|Уровень|%|Уверенность|
|-|-|-|-|-|-|-|
|61|How do LLMs work at a high level?|LLM|TS|B|55|H|
|62|Explain the transformer architecture|LLM|TS|B|50|H|
|63|Self-attention: Q, K, V; why scale by √d|LLM|TS|B|45|H|
|64|Why multiple attention heads|LLM|TS|B|30|M|
|65|Causal masking; decoder-only vs encoder-decoder|LLM|TS|B|30|M|
|66|Tokenization, BPE, why subwords|LLM|TS|B|40|H|
|67|What does the model actually receive from a prompt?|LLM|TS|B|25|H|
|68|Tokenizer quirks: letter counting, math, multilingual cost|LLM|TS|B|25|M|
|69|What embeddings are and how they're learned|LLM|TS|B|35|H|
|70|Positional encodings: sinusoidal, learned, RoPE|LLM|TS|B|25|M|
|71|Temperature, top-k, top-p|LLM|TS|B|50|H|
|72|Greedy vs beam search vs sampling|LLM|TS|B|25|M|
|73|Why outputs vary even at temperature 0|LLM|TS|B|20|M|
|74|Context window: exceeding it, long documents|LLM|TS|B|45|H|
|75|KV cache: what it is, why it speeds decoding|LLM|TS|B|40|H|
|76|Prefill vs decode; why the first token is slow|INF|TS|B|30|H|
|77|Attention cost vs sequence length; long-context tricks|LLM|TS|B|25|M|
|78|What FlashAttention optimizes|LLM|TS|B|20|M|
|79|MQA / GQA / MLA trade-offs|LLM|TS|B|15|H|
|80|MoE: routing, active vs total params|LLM|TS|B|25|M|
|81|Reasoning models and test-time compute; when to use|LLM|TS|B|35|M|
|82|Pretraining → SFT → RLHF pipeline|LLM|TS|B|35|H|
|83|Why LLMs hallucinate|LLM|TS|B|45|H|
|84|Scaling laws, Chinchilla|LLM|TS|B|15|M|
|85|Logprobs and their production uses|LLM|TS|B|20|H|
|86|LayerNorm vs RMSNorm, pre-norm|LLM|TS|B|10|H|
|87|SwiGLU / gated FFN activations|LLM|TS|St|8|H|
|88|Why residual connections|LLM|TS|B|15|M|
|89|Cross-entropy loss and perplexity|LLM|TS|B|20|M|
|90|Open vs closed weights as an engineer|LLM|TS|B|30|H|
|91|Distillation in the LLM ecosystem|LLM|TS|B|20|H|
|92|Context rot / long-context degradation|LLM|TS|B|20|M|
|93|Structured outputs: JSON mode vs constrained decoding|PRM|TS|B|40|H|
|94|How grammar-constrained decoding works|PRM|TS|B|15|M|
|95|Prompting techniques: few-shot, CoT, roles|PRM|TS|B|45|H|
|96|Context engineering: what goes into context and why|PRM|TS|B|35|H|
|97|Model ignores instructions: how to debug|PRM|TS|B|35|H|
|98|Prompt caching; structuring prompts for hits|PRM|TS|B|30|M|
|99|System prompt design and versioning|PRM|TS|B|25|M|
|100|Dynamic few-shot example selection|PRM|TS|B|15|M|
|101|Prompt compression / context compaction|PRM|TS|B|15|M|
|102|Prompt brittleness across model versions|PRM|TS|B|25|M|
|103|Implement scaled dot-product attention (NumPy)|ML|ML|B|25|H|
|104|Implement batched causal multi-head attention|ML|ML|B|20|H|
|105|Implement BPE tokenizer training|ML|ML|B|12|H|
|106|Implement top-k / top-p sampling|ML|ML|B|15|H|
|107|Implement a KV-cached generation loop|ML|ML|B|10|H|
|108|Numerically stable softmax; layernorm|ML|ML|B|15|M|
|109|Find bugs in a transformer training notebook|ML|ML|B|15|H|
|110|Implement beam search|ML|ML|B|8|H|
|111|Implement grouped-query attention*|ML|ML|St|5|L|
|112|Induction heads / interpretability basics|LLM|TS|St|5|H|
|113|ViT / CLIP basics|MM|TS|B|12|M|
|114|How multimodal LLMs ingest images|MM|TS|B|15|M|
|115|A recent AI paper/development you care about|LLM|BH|B|35|H|

### P3. Agent with tool use + MCP (№116–165)
- **Цель:** надёжный агент без фреймворка, затем на LangGraph.
- **Стек:** function calling, MCP-сервер, песочница (Docker), трейсинг.
- **Этапы:** цикл агента и схемы tools → память, HITL, MCP → trajectory evals и injection-тесты.
- **Готово, когда:** у агента 4 tools, есть лимиты шагов и бюджета, отчёт о надёжности.

|№|Вопрос|Тема|Раунд|Уровень|%|Уверенность|
|-|-|-|-|-|-|-|
|116|What makes a system agentic?|AGT|TS|B|55|H|
|117|Agent components beyond the LLM|AGT|TS|B|45|H|
|118|How function/tool calling works|AGT|TS|B|45|H|
|119|How agents choose which tool|AGT|TS|B|30|H|
|120|When an agent is the wrong solution; workflow vs agent|AGT|TS|B|40|H|
|121|ReAct vs plan-and-execute|AGT|TS|B|30|M|
|122|Detecting and stopping infinite loops|AGT|TS|B|30|H|
|123|Termination: step, time, budget limits|AGT|TS|B|25|H|
|124|Tool failures, retries, idempotency|AGT|TS|B|35|H|
|125|Designing tool schemas models use correctly|AGT|TS|B|25|H|
|126|Too many tools: tool retrieval/selection|AGT|TS|B|15|M|
|127|What MCP is: host, client, server|AGT|TS|B|30|H|
|128|MCP vs direct function calling; when not MCP|AGT|TS|B|20|H|
|129|MCP transports and auth (OAuth, token audience)|AGT|TS|St|10|M|
|130|Agent memory: short/long-term, episodic|AGT|TS|B|35|H|
|131|Design cross-conversation memory (ChatGPT-style)|SD|SD|B|20|H|
|132|Multi-agent: when worth it, orchestration patterns|AGT|TS|B|35|H|
|133|Design a multi-agent system|SD|SD|B|20|H|
|134|State and checkpointing for long-running agents|AGT|SD|B|20|M|
|135|Human-in-the-loop approvals|AGT|SD|B|25|M|
|136|Sandboxing tool/code execution|SEC|SD|B|25|H|
|137|Biggest security risks of tool-using agents|SEC|TS|B|35|H|
|138|Lethal trifecta and data exfiltration|SEC|TS|St|15|M|
|139|Tool poisoning, confused deputy in MCP|SEC|TS|St|10|M|
|140|Least-privilege permissions for agents|SEC|SD|B|25|M|
|141|Evaluating agents: success, tool accuracy, trajectories|EVL|TS|B|35|H|
|142|Trajectory vs outcome evaluation|EVL|TS|B|20|M|
|143|Monitoring and tracing agents in production|OPS|TS|B|30|H|
|144|Controlling agent cost and latency|OPS|TS|B|25|M|
|145|Where tool-use and retrieval race; observable failures|AGT|SD|B|10|H|
|146|Agent that triages tickets, drafts replies, escalates|SD|SD|B|35|H|
|147|Design a code-review agent|SD|SD|B|15|H|
|148|Multi-step workflow agent (scheduling, email)|SD|SD|B|15|H|
|149|Design a browser/computer-use agent*|SD|SD|St|10|L|
|150|Architecture of a coding agent (Claude Code/Cursor)|SD|SD|B|20|M|
|151|Implement a tool-calling agent loop from scratch|CD|ML|B|25|H|
|152|Tool loop with structured-output validation|CD|ML|B|20|H|
|153|Fix an agent stuck in a loop (debug task)|CD|ML|B|10|H|
|154|LangGraph/frameworks vs plain code|AGT|TS|B|25|M|
|155|Explain agents to non-technical stakeholders|BH|BH|B|20|H|
|156|Parallel tool calls and dependencies*|AGT|TS|B|10|L|
|157|Context management in long runs (compaction, subagents)|AGT|TS|B|20|M|
|158|Self-correction / reflection|AGT|TS|B|20|M|
|159|Compounding error over many steps|AGT|TS|B|20|M|
|160|Deterministic replay and testing of agents|EVL|TS|B|15|M|
|161|A2A / agent interoperability protocols*|AGT|TS|B|8|L|
|162|Routing planning to reasoning vs small models|AGT|TS|B|12|M|
|163|Guardrails for irreversible agent actions|SEC|SD|B|20|M|
|164|Where to draw the autonomy boundary|AGT|SD|St|15|M|
|165|Agent platform shared by many teams*|SD|SD|St|12|L|

### P4. Eval platform (№166–215)
- **Цель:** evals как release gate для P1 и P3.
- **Стек:** pytest, Langfuse или Braintrust, LLM-judge, CI.
- **Этапы:** error analysis → judge и его валидация → регрессия в CI → онлайн-метрики и A/B.
- **Готово, когда:** у judge посчитаны TPR/TNR, CI блокирует регрессию.

|№|Вопрос|Тема|Раунд|Уровень|%|Уверенность|
|-|-|-|-|-|-|-|
|166|How do you evaluate an LLM app/chatbot?|EVL|TS|B|65|H|
|167|Metrics for LLM performance|EVL|TS|B|45|H|
|168|Building a golden dataset|EVL|TS|B|40|H|
|169|Error analysis: discovering failure modes|EVL|TS|B|25|M|
|170|LLM-as-judge: design and biases|EVL|TS|B|45|H|
|171|Validating a judge vs humans (TPR/TNR)|EVL|TS|B|20|M|
|172|Binary pass/fail vs Likert scores|EVL|TS|B|15|M|
|173|Pairwise comparison and position bias|EVL|TS|B|15|M|
|174|Detecting and mitigating hallucinations|EVL|TS|B|60|H|
|175|Measuring hallucination rate in production|EVL|TS|B|30|H|
|176|Offline vs online evaluation|EVL|TS|B|35|M|
|177|Testing a new model before full rollout|EVL|TS|B|35|H|
|178|A/B testing LLM features: metrics, sample size|EVL|TS|B|30|M|
|179|Regression suite for prompts in CI|EVL|TS|B|30|H|
|180|Evals as a release gate|EVL|SD|B|25|M|
|181|Benchmark limits and contamination|EVL|TS|B|20|H|
|182|Has the model memorized our eval set?|EVL|TS|B|8|H|
|183|Are BLEU/ROUGE/BERTScore useful?|EVL|TS|B|20|M|
|184|Evaluating summarization; preventing factual errors|EVL|TS|B|25|H|
|185|Ensuring consistent, accurate outputs|EVL|TS|B|30|H|
|186|Evaluating multi-turn conversations|EVL|TS|B|20|M|
|187|Explicit and implicit user feedback signals|EVL|TS|B|20|M|
|188|Annotation and inter-annotator agreement|EVL|TS|B|15|M|
|189|Synthetic eval data and its risks|EVL|TS|B|15|M|
|190|Significance with small eval sets|EVL|TS|B|15|M|
|191|Eval scores up but users complain: now what?|EVL|TS|B|20|M|
|192|Precision/recall for LLM classifiers|EVL|TS|B|20|M|
|193|Calibration and abstention thresholds|EVL|TS|B|15|M|
|194|Eval drift; when to retire evals|EVL|TS|B|10|M|
|195|Operational and business metrics for AI|EVL|TS|B|35|H|
|196|Managing eval cost|EVL|TS|B|10|M|
|197|Same model as generator and judge?|EVL|TS|B|10|M|
|198|Design an org-wide eval platform|SD|SD|St|20|M|
|199|Red-teaming / adversarial testing|SEC|TS|B|20|H|
|200|Safety evals: toxicity, bias|SEC|TS|B|15|M|
|201|Code a small eval harness with a judge|CD|ML|B|15|M|
|202|Compute recall@k / nDCG in code|CD|ML|B|10|M|
|203|Evaluating voice/multimodal outputs*|EVL|TS|B|8|L|
|204|Online guardrail metrics vs offline evals*|EVL|TS|B|8|L|
|205|Canary and shadow deployments for LLMs|OPS|TS|B|20|M|
|206|How to know a prompt change helped|EVL|TS|B|30|M|
|207|Slice-based failure analysis|EVL|TS|B|12|M|
|208|Agent metrics: tool selection, action advancement|EVL|TS|B|15|H|
|209|Evaluating retrieval and generation separately|EVL|TS|B|25|M|
|210|Human vs automatic evaluation trade-offs|EVL|TS|B|20|M|
|211|Rubric design for judge prompts|EVL|TS|B|15|M|
|212|Goodhart: overfitting to evals|EVL|TS|St|12|M|
|213|Non-determinism: multiple samples, pass@k|EVL|TS|B|15|M|
|214|Tools: LangSmith, Langfuse, Braintrust, Ragas|EVL|TS|B|20|M|
|215|Defining success metrics before building|EVL|SD|St|25|M|

### P5. Inference service (№216–265)
- **Цель:** открытая модель на vLLM с нагрузочным тестом и калькулятором стоимости и памяти.
- **Стек:** vLLM, Locust, Prometheus, арендованный GPU.
- **Этапы:** serving и метрики → память, квантизация, speculative decoding → стоимость и capacity.
- **Готово, когда:** есть таблица TTFT/TPOT/throughput и расчёт break-even между API и self-host.

|№|Вопрос|Тема|Раунд|Уровень|%|Уверенность|
|-|-|-|-|-|-|-|
|216|How do you reduce latency in GenAI apps?|INF|TS|B|50|H|
|217|TTFT vs TPOT vs throughput; percentiles|INF|TS|B|30|M|
|218|Implementing streaming responses|INF|TS|B|30|H|
|219|Why decode is memory-bound|INF|TS|B|15|H|
|220|Static vs continuous batching|INF|TS|B|20|H|
|221|PagedAttention and vLLM|INF|TS|B|20|H|
|222|Derive KV-cache size; compute for a 70B model|INF|TS|B|15|H|
|223|GPU memory to serve 70B in FP16/INT8|INF|TS|B|25|H|
|224|GPU memory to fine-tune 7B: full vs LoRA|INF|TS|B|15|M|
|225|Quantization: INT8/INT4/FP8, GPTQ vs AWQ|INF|TS|B|30|H|
|226|Measuring quantization quality loss|INF|TS|B|15|M|
|227|Speculative decoding and when it fails|INF|TS|B|20|H|
|228|Tensor vs pipeline vs data parallelism|INF|TS|B|15|H|
|229|Self-host vs API: cost break-even|INF|SD|B|35|M|
|230|Estimating cost per request/token|INF|SD|B|30|H|
|231|Server-side prefix caching|INF|TS|B|15|M|
|232|GPU autoscaling, cold starts, capacity|INF|SD|B|20|H|
|233|vLLM vs TGI vs TensorRT-LLM vs SGLang|INF|TS|B|15|M|
|234|Routing small/large models to cut cost|OPS|SD|B|35|M|
|235|Distillation for latency/cost|INF|TS|B|20|M|
|236|Disaggregated prefill/decode|INF|TS|St|8|M|
|237|Multi-LoRA serving|INF|TS|St|8|M|
|238|Design an LLM inference platform|SD|SD|St|20|H|
|239|Multi-region inference with a TTFT SLA|SD|SD|St|10|H|
|240|Image-generation pipeline for millions|SD|SD|B|8|H|
|241|HBM bandwidth, arithmetic intensity, roofline|INF|TS|St|10|H|
|242|GPU memory hierarchy|INF|TS|St|8|H|
|243|Why GPUs rather than CPUs for inference|INF|TS|B|10|H|
|244|Batch vs real-time inference workloads|INF|SD|B|15|M|
|245|Throughput vs latency; goodput|INF|TS|B|15|H|
|246|KV-cache quantization/offloading|INF|TS|St|8|M|
|247|Cost of long-context serving|INF|TS|B|12|M|
|248|Edge / on-device inference|INF|SD|B|10|M|
|249|Model versioning and rollout|OPS|SD|B|20|H|
|250|KV-aware load balancing|INF|SD|St|8|M|
|251|Handling a 10x traffic spike|INF|SD|B|20|M|
|252|Scale an AI chat feature to 1M DAU|SD|SD|B|25|H|
|253|Profiling slow inference|INF|TS|B|15|M|
|254|Embedding service at scale: batching|INF|SD|B|12|M|
|255|Timeouts and cancellation in streaming*|INF|SD|B|8|L|
|256|Fine-tuned small model vs prompted large model cost|INF|SD|B|20|M|
|257|Estimate GPUs needed for X QPS|INF|SD|B|15|H|
|258|Deploy a large model: GPUs, versioning, caching|SD|SD|B|20|H|
|259|Toy continuous-batching scheduler*|CD|ML|St|5|L|
|260|Batch embedding requests in code*|CD|CD|B|5|L|
|261|Inference unit economics dashboard|OPS|SD|St|15|M|
|262|Latency/cost impact of reasoning models|INF|TS|B|15|M|
|263|Latency overhead of structured outputs*|INF|TS|B|5|L|
|264|Choosing GPU types for a workload|INF|SD|St|10|M|
|265|Fast LLM-powered autocomplete|SD|SD|B|10|H|

### P6. Fine-tuning pipeline + ML foundations (№266–315)
- **Цель:** QLoRA SFT и DPO на задаче из P1, сравнение с промптингом и вывод «надо ли дообучать».
- **Стек:** HF TRL, PEFT, bitsandbytes.
- **Этапы:** данные → SFT/LoRA → DPO → eval против baseline → повторение ML-базы.
- **Готово, когда:** готов отчёт до/после и обосновано решение.

|№|Вопрос|Тема|Раунд|Уровень|%|Уверенность|
|-|-|-|-|-|-|-|
|266|When to fine-tune vs prompt vs RAG|FT|TS|B|55|H|
|267|A case where you would NOT fine-tune|FT|TS|B|25|M|
|268|Pretraining vs fine-tuning|FT|TS|B|30|H|
|269|SFT data: format, size, quality|FT|TS|B|25|M|
|270|How LoRA works (math)|FT|TS|B|30|H|
|271|QLoRA: why 4-bit, NF4|FT|TS|B|20|H|
|272|LoRA rank, alpha, target modules|FT|TS|B|12|H|
|273|LoRA vs full FT vs other PEFT|FT|TS|B|20|H|
|274|Catastrophic forgetting and mitigation|FT|TS|B|20|H|
|275|RLHF: reward model + PPO|FT|TS|B|20|H|
|276|DPO vs RLHF|FT|TS|B|15|H|
|277|GRPO and RL with verifiable rewards|FT|TS|B|10|M|
|278|Why SFT before DPO|FT|TS|B|8|M|
|279|Turning production logs into FT data|FT|SD|B|15|M|
|280|Synthetic FT data; model collapse|FT|TS|B|12|H|
|281|Distilling a large model into a small one|FT|SD|B|20|M|
|282|Evaluating a fine-tune; general regressions|FT|TS|B|20|M|
|283|Overfitting signs; LR and epochs|FT|TS|B|15|M|
|284|Fine-tuning embedders/rerankers|FT|TS|B|10|M|
|285|Provider FT API vs self-hosted training|FT|SD|B|15|M|
|286|Plan: fine-tune 13B on one A100|FT|TS|B|8|H|
|287|Fine-tuning for tool use/structured output|FT|TS|B|10|M|
|288|Governance of FT data: PII, licensing|FT|TS|B|12|M|
|289|Constitutional AI / RLAIF|FT|TS|B|8|H|
|290|BF16 vs FP16 mixed precision|FT|TS|B|12|M|
|291|Gradient checkpointing and accumulation|FT|TS|St|8|M|
|292|FSDP / DeepSpeed ZeRO basics|FT|TS|St|8|M|
|293|Design a fine-tuning pipeline (MLOps)|SD|SD|B|15|M|
|294|Bias-variance trade-off|ML|TS|B|20|H|
|295|Precision/recall/F1; when accuracy misleads|ML|TS|B|25|H|
|296|Overfitting and regularization|ML|TS|B|20|H|
|297|Data leakage examples|ML|TS|B|12|H|
|298|Gradient descent, Adam, LR schedules|ML|TS|B|15|M|
|299|Vanishing/exploding gradients|ML|TS|B|10|M|
|300|Train/val/test, cross-validation|ML|TS|B|12|M|
|301|Class imbalance|ML|TS|B|12|M|
|302|Logistic regression from scratch|ML|ML|B|8|H|
|303|NN training loop in NumPy/PyTorch|ML|ML|B|12|H|
|304|Vectorized k-means / kNN|ML|ML|B|12|H|
|305|Hypothesis testing, p-values|ML|TS|B|12|H|
|306|Confidence intervals, bootstrap|ML|TS|B|10|M|
|307|Activation functions: sigmoid→ReLU→GELU|ML|TS|B|10|H|
|308|Dropout, batch norm|ML|TS|B|10|M|
|309|ROC-AUC vs PR-AUC|ML|TS|B|10|M|
|310|GBDT vs NN on tabular data|ML|TS|B|8|H|
|311|Feature engineering vs representation learning|ML|TS|B|8|H|
|312|Detecting data/concept drift|ML|TS|B|15|M|
|313|Classic ML design: fraud detection|SD|SD|B|15|H|
|314|Probability puzzle / Bayes|ML|TS|B|8|M|
|315|Classifier with noisy labels (coding)|ML|ML|B|8|H|

### P7. LLM gateway, LLMOps и safety (№316–365)
- **Цель:** шлюз перед P1 и P3 с роутингом, fallback, кэшем, лимитами, бюджетами, guardrails и редакцией PII.
- **Стек:** LiteLLM или свой FastAPI, Redis, OpenTelemetry.
- **Готово, когда:** сбой провайдера отрабатывается автоматически, а injection-набор проходит.

|№|Вопрос|Тема|Раунд|Уровень|%|Уверенность|
|-|-|-|-|-|-|-|
|316|What is an LLM gateway and why|OPS|TS|B|25|H|
|317|Rate limiting/throttling for LLM APIs|OPS|TS|B|25|H|
|318|Fallbacks and graceful degradation on outages|OPS|SD|B|30|H|
|319|Retries, backoff, idempotency for LLM calls|OPS|CD|B|25|M|
|320|Semantic cache: design, invalidation, risks|OPS|SD|B|30|H|
|321|Exact vs semantic caching|OPS|TS|B|15|M|
|322|Logging and tracing LLM apps (OpenTelemetry)|OPS|TS|B|30|H|
|323|Monitoring a model in production|OPS|TS|B|35|H|
|324|Budgeting and capping LLM spend|OPS|TS|B|25|H|
|325|Cost attribution per tenant/feature|OPS|SD|St|12|M|
|326|CI/CD for AI vs traditional|OPS|TS|B|25|H|
|327|Feature flags in AI deployments|OPS|TS|B|12|H|
|328|Prompt registry and versioning|OPS|TS|B|20|M|
|329|Managing API keys and secrets|OPS|TS|B|12|H|
|330|Vendor lock-in; multi-provider abstraction|OPS|SD|B|20|M|
|331|Handling provider model deprecations|OPS|SD|B|12|M|
|332|Queues and async batch LLM jobs|OPS|SD|B|15|M|
|333|Design a company-wide LLM gateway|SD|SD|St|15|M|
|334|Circuit breakers and timeouts|OPS|SD|B|15|M|
|335|SLOs for LLM features|OPS|SD|St|15|M|
|336|Prompt injection: direct vs indirect|SEC|TS|B|45|H|
|337|Defending against injection and jailbreaks|SEC|TS|B|40|H|
|338|Jailbreak vs prompt injection|SEC|TS|B|15|M|
|339|Guardrails: when and how (input/output)|SEC|TS|B|35|H|
|340|PII in prompts and logs|SEC|TS|B|30|H|
|341|OWASP LLM Top 10|SEC|TS|B|15|M|
|342|System-prompt leakage; no secrets in prompts|SEC|TS|B|15|M|
|343|Sending regulated data to a closed API|SEC|TS|B|15|H|
|344|Content moderation pipeline|SEC|SD|B|25|H|
|345|Validating outputs before execution (SQL, code)|SEC|SD|B|20|M|
|346|Insecure output handling: markdown/link exfiltration|SEC|TS|St|10|M|
|347|Data poisoning and supply chain|SEC|TS|B|8|M|
|348|AI governance: audit logs, EU AI Act|SEC|TS|St|12|M|
|349|Bias and fairness|SEC|TS|B|15|M|
|350|Velocity vs safety; delaying a launch under pressure|BH|BH|B|20|H|
|351|Watermarking / detecting AI content|SEC|TS|B|5|H|
|352|Multi-tenant isolation|SEC|SD|St|12|M|
|353|Abuse detection on LLM endpoints*|SEC|SD|B|8|L|
|354|Regression tests for injection defenses|SEC|TS|B|10|M|
|355|Designing a red-team program*|SEC|SD|St|8|L|
|356|Incident response for an AI failure|OPS|BH|B|20|M|
|357|What to log for RAG observability|OPS|TS|B|20|M|
|358|Input distribution drift in LLM apps|OPS|TS|B|15|M|
|359|Handling 429s and quotas at scale|OPS|SD|B|15|M|
|360|Criteria for choosing a model|OPS|TS|B|35|M|
|361|Kill-switch and rollback for LLM features*|OPS|SD|B|8|L|
|362|Docker/K8s for AI services|OPS|TS|B|20|M|
|363|AI platform roadmap for an org*|SD|DD|St|10|L|
|364|Retention/deletion of chat logs (GDPR)|SEC|SD|B|12|M|
|365|Code an LLM client with retries, timeouts, fallback|CD|CD|B|20|H|

### P8. AI system design portfolio + backend (№366–410)
- **Цель:** 12 дизайнов, отработанных вслух по 45 минут по схеме: требования → масштаб → архитектура → данные → evals → безопасность → стоимость → сбои.
- **Готово, когда:** каждый дизайн уложен в 45 минут и даёт 3 явных trade-off.

|№|Вопрос|Тема|Раунд|Уровень|%|Уверенность|
|-|-|-|-|-|-|-|
|366|Design a customer-support chatbot|SD|SD|B|45|H|
|367|Design ChatGPT / an LLM chat service|SD|SD|B|30|H|
|368|LLM chat with retrieval and tool use|SD|SD|B|25|H|
|369|Enterprise search assistant with per-stage evals|SD|SD|B|30|H|
|370|Perplexity-like real-time search|SD|SD|B|15|H|
|371|Copilot-like coding assistant|SD|SD|B|20|H|
|372|Document processing (payslips, IDs)|SD|SD|B|20|H|
|373|Clinical notes → insurance billing|SD|SD|B|8|H|
|374|Legal contract generation with compliance|SD|SD|B|10|H|
|375|Real-time voice agent: latency budget|SD|SD|B|20|H|
|376|Voice: turn detection and barge-in|MM|SD|B|12|H|
|377|Cascade STT→LLM→TTS vs speech-to-speech|MM|SD|B|12|H|
|378|Hospital voice assistant (noise, privacy)|SD|SD|B|8|H|
|379|Content/policy violation detection|SD|SD|B|20|H|
|380|AI recommendation system|SD|SD|B|15|H|
|381|Semantic search over 750M profiles <500ms|SD|SD|B|8|H|
|382|Internal Slack HR bot|SD|SD|B|12|H|
|383|LLM email assistant (triage, drafts)*|SD|SD|B|8|L|
|384|Meeting summarization|SD|SD|B|10|M|
|385|Text-to-SQL analytics assistant|SD|SD|B|15|M|
|386|Image-understanding product|MM|SD|B|10|M|
|387|AI tutor / mock interviewer*|SD|SD|B|5|L|
|388|Distributed search: 1B docs, 1M QPS|SD|SD|St|15|H|
|389|Classic SD (URL shortener, payments, webhooks)|BE|SD|B|40|H|
|390|Design a rate limiter|BE|SD|B|20|H|
|391|Distributed cache / KV store|BE|SD|B|15|M|
|392|Message queues: when, which|BE|TS|B|20|H|
|393|SQL vs NoSQL for AI workloads|BE|TS|B|20|H|
|394|Consistency, CAP, idempotency|BE|TS|B|15|M|
|395|Sharding and replication|BE|SD|B|15|M|
|396|WebSocket vs SSE for streaming|BE|TS|B|15|M|
|397|API design for LLM products (async jobs)|BE|SD|B|15|M|
|398|Ingestion pipelines: batch vs streaming|DE|SD|B|15|M|
|399|Data quality and lineage for AI|DE|SD|St|10|M|
|400|Web crawler design|BE|SD|B|10|H|
|401|Your framework for AI system design|SD|SD|B|40|H|
|402|Cost-latency-quality triangle|SD|SD|B|35|H|
|403|AI app from kickoff to deployment|SD|DD|B|20|H|
|404|Back-of-envelope estimates for AI systems|SD|SD|B|25|M|
|405|What happens when the model is wrong|SD|SD|B|35|H|
|406|Build vs buy; vendor selection|SD|SD|St|20|M|
|407|Prototype → production migration plan|SD|SD|St|20|M|
|408|Untrusted input and tool permissions|SD|SD|B|15|H|
|409|Caching and reuse design round|SD|SD|B|15|H|
|410|Classic: chess game / cloud IDE|BE|SD|B|8|H|

### P9. Coding gym (№411–450)
- **Цель:** 2 medium за 45 минут без AI, плюс уверенный AI-assisted раунд.
- **Стек:** Python, NeetCode-паттерны, Cursor или Claude Code.
- **Готово, когда:** medium решается за 20–25 минут, а AI-assisted задача проходит фазы bugfix → feature → optimize вслух.

|№|Вопрос|Тема|Раунд|Уровень|%|Уверенность|
|-|-|-|-|-|-|-|
|411|LeetCode medium: arrays/hash maps|CD|CD|B|60|H|
|412|Graphs BFS/DFS (grid simulation)|CD|CD|B|35|H|
|413|Trees and recursion|CD|CD|B|30|H|
|414|Heaps / top-k|CD|CD|B|25|M|
|415|Intervals, sorting, merging sorted lists|CD|CD|B|20|H|
|416|Implement a trie|CD|CD|B|12|H|
|417|Rotate a matrix|CD|CD|B|10|H|
|418|Sliding window / two pointers|CD|CD|B|25|M|
|419|LRU cache|CD|CD|B|15|M|
|420|In-memory DB with TTL/transactions (progressive)|CD|CD|B|15|H|
|421|Multi-level bank system|CD|CD|B|10|H|
|422|Implement a rate limiter|CD|CD|B|15|H|
|423|Concurrent web crawler|CD|CD|B|10|H|
|424|Python asyncio and the event loop|CD|TS|B|25|H|
|425|Threads vs processes vs asyncio; GIL|CD|TS|B|20|M|
|426|Concurrent LLM calls with semaphore/backoff|CD|CD|B|15|M|
|427|Generators, decorators, context managers|CD|TS|B|15|M|
|428|Type hints and pydantic validation|CD|TS|B|15|M|
|429|Data manipulation (pandas group-by)|CD|CD|B|20|H|
|430|Writing SQL queries|CD|CD|B|20|H|
|431|AI-assisted round: direct, verify, explain|CD|CD|B|35|H|
|432|Multi-file codebase: fix, extend, optimize|CD|CD|B|25|H|
|433|Reviewing a (possibly AI-written) PR|CD|CD|B|15|M|
|434|Testing non-deterministic LLM code|CD|CD|B|15|M|
|435|Matrix prefix products / parallel scan|ML|ML|St|5|H|
|436|Vectorized 1-NN rewritten as a linear layer|ML|ML|B|5|H|
|437|Cosine similarity in NumPy|ML|ML|B|20|H|
|438|Robustly parsing/validating LLM JSON|CD|CD|B|15|M|
|439|Streaming SSE token parser*|CD|CD|B|5|L|
|440|Dynamic programming|CD|CD|B|15|M|
|441|Binary search|CD|CD|B|15|M|
|442|Linked lists|CD|CD|B|12|H|
|443|OOP design for an extensible system|CD|CD|B|20|M|
|444|Big-O complexity analysis|CD|CD|B|40|M|
|445|Take-home: build a small RAG/agent|CD|TH|B|35|H|
|446|Defending your take-home|CD|DD|B|30|H|
|447|Git workflows|CD|TS|B|8|H|
|448|How you use AI coding tools (Cursor, Claude Code)|CD|BH|B|25|H|
|449|Debugging a flaky production issue live*|CD|CD|B|10|L|
|450|JS event loop / full-stack basics|CD|TS|B|10|H|

### P10. Staff narrative: deep dive, behavioral, leadership (№451–500)
- **Цель:** 12–15 STAR-историй с цифрами, 5-минутный питч проекта и 30-минутная презентация.
- **Готово, когда:** каждая история отвечает на 3–4 разных вопроса, а Staff-истории показывают влияние на несколько команд.

|№|Вопрос|Тема|Раунд|Уровень|%|Уверенность|
|-|-|-|-|-|-|-|
|451|Tell me about yourself|BH|BH|B|95|H|
|452|Why this company / why AI?|BH|BH|B|90|H|
|453|Walk me through an AI project end-to-end|DD|DD|B|85|H|
|454|Your most technically challenging project|DD|DD|B|60|H|
|455|Your actual role; who made decisions|DD|DD|B|50|H|
|456|Why that approach over alternatives|DD|DD|B|55|H|
|457|What went wrong; what you'd change|DD|DD|B|50|H|
|458|Business problem and impact|DD|DD|B|45|H|
|459|Reducing cost/latency of a production AI system|BH|BH|B|35|H|
|460|Conflict with a colleague/stakeholder|BH|BH|B|60|H|
|461|A failure and what you learned|BH|BH|B|60|H|
|462|Disagree and commit; pushing back|BH|BH|B|45|M|
|463|Handling an ambiguous problem|BH|BH|B|50|M|
|464|Deadline: quality vs speed trade-off|BH|BH|B|40|M|
|465|Mentoring others|BH|BH|B|40|M|
|466|Influence without authority across teams|BH|BH|St|55|M|
|467|Setting multi-quarter technical direction|BH|BH|St|45|M|
|468|Driving a cross-team project to completion|BH|BH|St|45|M|
|469|Saying no / descoping|BH|BH|B|25|M|
|470|Feedback you received and acted on|BH|BH|B|35|M|
|471|Building something against your values|BH|BH|B|15|H|
|472|What AI safety means to you|BH|BH|B|20|H|
|473|Defend a view most people you respect reject|BH|BH|B|12|H|
|474|A hard prompt-engineering problem you solved|DD|DD|B|20|H|
|475|Optimizing a process for scale/efficiency|BH|BH|B|25|H|
|476|A production incident you owned|BH|BH|B|40|M|
|477|Prioritizing technical debt|BH|BH|St|25|M|
|478|Raising the bar: standards, design reviews|BH|BH|St|25|M|
|479|Contribution to hiring|BH|BH|St|15|M|
|480|Explaining a technical decision to executives|BH|BH|B|30|H|
|481|Handling a pivot / changed priorities|BH|BH|B|25|M|
|482|Biggest measurable impact|BH|BH|B|40|M|
|483|Side projects built with AI|BH|BH|B|25|H|
|484|Where you see yourself in 3–5 years|BH|BH|B|35|H|
|485|How you evaluate a new AI tool before adopting|BH|BH|B|20|M|
|486|What questions do you have for us?|BH|BH|B|90|H|
|487|Compensation expectations|BH|BH|B|80|H|
|488|Making the ROI case for an AI investment|BH|BH|St|20|M|
|489|Getting a team to adopt evals/new practice|BH|BH|B|30|M|
|490|Handling an underperforming teammate|BH|BH|St|15|M|
|491|Working with PM, design, data science|BH|BH|B|25|M|
|492|Customer-facing technical conversation|BH|BH|B|15|H|
|493|Raising an ethical concern about a product|BH|BH|B|20|M|
|494|Deciding with incomplete data|BH|BH|B|30|M|
|495|Scaling AI practices across teams|BH|BH|St|20|M|
|496|Going beyond your scope / ownership|BH|BH|B|30|M|
|497|How you prioritize a roadmap|BH|BH|St|20|M|
|498|An architecture decision that aged well/badly|BH|BH|St|20|M|
|499|30–45 min presentation of a past project|DD|DD|St|25|H|
|500|Explain a complex concept simply|BH|BH|B|20|M|

## Календарь на 30 дней
Каждый день начинается с 20 минут повторения вопросов предыдущего дня вслух.

|День|Проект/этап|Что сделать|№|Результат|
|-|-|-|-|-|
|1|P1 база|Мин: ingest, chunk, embed, цитаты. Доп: PDF с таблицами|1–20|RAG на 200 документах|
|2|P1 поиск|Мин: BM25+вектор, RRF, rerank. Доп: HyDE|21–40|3 конфигурации сравнены|
|3|P1 оценка|Мин: golden set на 50 вопросов, recall@k, разбор 20 ошибок. Доп: GraphRAG|41–60|Метрики, failure modes|
|4|P4 evals I|Мин: error analysis, judge, сверка с людьми. Доп: pairwise|166–190|Judge с TPR/TNR|
|5|P4 evals II|Мин: регрессия в CI, онлайн-метрики, план A/B. Доп: дашборд|191–215|Eval-gate|
|6|P10 истории|Мин: 8 STAR-историй, питч на 5 минут. Доп: видео|451–475|Банк историй|
|7|Mock 1|Мин: дизайн support-бота, повтор P≥50%. Доп: разбор|366–368, 401, 402, 405|Список пробелов|
|8|P3 агент I|Мин: цикл, схемы tools, ретраи. Доп: LangGraph|116–135|Агент с 4 tools|
|9|P3 агент II|Мин: MCP, память, HITL, песочница. Доп: multi-agent|136–150|MCP-интеграция|
|10|P3 надёжность|Мин: trajectory evals, injection, лимиты. Доп: трейсинг|151–165|Отчёт|
|11|P7 gateway|Мин: роутинг, fallback, кэш, лимиты. Доп: OTel|316–335|Gateway|
|12|P7 safety|Мин: guardrails, PII, injection-набор. Доп: OWASP|336–365|Защищённый пайплайн|
|13|P9 coding I|Мин: 4 medium-задачи. Доп: LRU, KV с TTL|411–430|≤25 мин на задачу|
|14|Mock 2|Мин: задача без AI + AI-assisted. Доп: asyncio|431–450|Оценка по 4 критериям|
|15|P2 теория|Мин: токены, эмбеддинги, attention, sampling вслух. Доп: RoPE|61–80|Шпаргалка|
|16|P2 код|Мин: attention, MHA, top-p, KV loop. Доп: BPE|81–92, 103–110|Ноутбук с тестами|
|17|P2 модели/промпты|Мин: MoE, GQA, reasoning, structured outputs. Доп: interpretability|93–102, 111–115|JSON-схемы в P1|
|18|P5 serving|Мин: vLLM, нагрузочный тест, TTFT/TPOT. Доп: SGLang|216–240|Бенчмарк|
|19|P5 математика|Мин: память, квантизация, spec decoding, стоимость. Доп: break-even|241–265|Калькулятор GPU|
|20|P8 дизайны I|Мин: 3 дизайна по 45 минут. Доп: Perplexity|369–374, 379–388|3 схемы|
|21|Mock 3 Staff|Мин: «LLM-платформа для 20 команд», 60 минут. Доп: ADR|165, 198, 238, 333|Разбор по рубрике Staff|
|22|P6 SFT|Мин: QLoRA 7B, сравнение с baseline. Доп: distillation|266–285|Отчёт до/после|
|23|P6 DPO|Мин: DPO на 500 пар, RLHF/GRPO. Доп: FSDP|286–293|Решение fine-tune/no|
|24|P6 ML-база|Мин: метрики, A/B-статистика, 2 задачи ML-coding. Доп: k-means|294–315|Карточки|
|25|P8 voice/backend|Мин: voice-агент, модерация, бэкенд. Доп: классический SD|375–378, 389–400, 403, 404, 406–410|2 дизайна|
|26|P10 Staff|Мин: 6 Staff-историй, презентация на 30 минут. Доп: ROI-кейс|476–500|Презентация|
|27|Mock 4|Мин: behavioral + deep dive с пиром. Доп: правки историй|451–500|Финальные истории|
|28|Повтор|Мин: все вопросы с P≥40% вслух. Доп: интервальное повторение|топ-100|≤15 слабых мест|
|29|Полный mock-loop|Мин: coding + SD + теория + behavioral (4 × 45 мин). Доп: разбор|случайные|Оценка готовности|
|30|Добивка|Мин: слабые места + целевая компания. Доп: отдых|слабые|Готов к циклу|

## Рекомендации
- Если до интервью меньше двух недель, делайте дни 1–7, 11–14 и 26–29: это закрывает примерно 70% ожидаемых попаданий.
- Цель — Staff. Каждый дизайн заканчивайте evals, стоимостью и планом миграции, а в каждой истории показывайте результат через других людей.
- Цель — frontier lab. Перенесите дни 16 и 19 в первую неделю и добавьте 3 дня классического coding.

## Ограничения
- **Нет репрезентативной статистики.** Агрегаторы (LLM Dojo, Land the Lab, LeetML, AceOffer) — продавцы курсов подготовки с малыми выборками и смещением в сторону SWE-ролей и топ-компаний. Цифры по вакансиям описывают требования, а не вопросы.
- **Данные противоречат друг другу.**
  - По Meta одни источники пишут, что AI-assisted заменяет один из двух coding-раундов, другие — что с апреля 2026 года оба раунда с AI. Отчёты кандидатов, на которые ссылается amigohelp.ai, объясняют расхождение уровнем. У E6 и ниже AI-раунд идёт в дополнение к обычному coding-раунду, а у E7+ и M1 coding-раунд один, и он с AI. Для Staff это существенно.
  - Официального гайда Google нет. В мае 2026 года Business Insider со ссылкой на внутренний документ сообщил о пилоте: в раунде code comprehension разрешён одобренный AI-ассистент (по словам представителя Google, Gemini). Пилот идёт со второй половины 2026 года на junior/mid-ролях в отдельных командах в США.
- **Точность оценок.** Вероятности ниже 10% стоит читать как «редко»: разница между 5% и 8% не значима.