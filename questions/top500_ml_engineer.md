# Подготовка к собеседованиям на senior/staff MLE за 30 дней: 500 вопросов, проекты, вероятности, план

Главный вывод: в 2026 году почти любой цикл собеседований на senior/staff MLE держится на трёх опорах: алгоритмический или практический кодинг, ML system design и behavioral вместе с разбором проекта. Поэтому за 30–60 часов надо глубоко проработать примерно 150 «ядерных» вопросов (P≥15%). Остальные 350 достаточно пройти карточками. Сильнее всего различаются формы кодинга: в Big Tech это LeetCode плюс AI-assisted, в AI-лабах практический прогрессивный кодинг и ML-кодинг с нуля, на русскоязычном рынке алгоритмы плюс классический ML.

## TL;DR
- **Что почти наверняка будет:** разбор вашего проекта (~75%), фреймворк ML system design (~60%), объяснение сложности кода (~70%), «почему мы» (~45%), bias-variance и дисбаланс классов (35–40%). Самые частые дизайн-задачи: рекомендации видео/ленты, CTR рекламы, модерация, фрод, RAG/чат-бот.
- **Как устроены процессы:** в Meta onsite из 4–5 раундов (2 coding, 1–2 ML design, behavioral), и с октября 2025, по данным interviewing.io, Meta в пилотном режиме случайно заменяет один из двух coding-раундов 60-минутным AI-enabled (в 2026 его распространяют на все SWE-роли). В Google 4 раунда (DSA, MLSD, ML domain, Googleyness). В Amazon Leadership Principles проверяют в каждом раунде. В Anthropic и OpenAI практический кодинг «уровнями» и ML-кодинг (attention, sampling, отладка). В Яндексе, Т-Банке и Авито алгоритмы, ML-теория и ML design. По ОАЭ данных мало, и они в основном про DS-роли.
- **План:** 12 проектов (GPT с нуля, RecSys retrieval+ranking, RAG+evals, LLM serving, ML-платформа, A/B и т.д.), 30 дней по 1–2 часа: сначала вопросы с высокой вероятностью, 5 моков, повторения на 7/14/21/28 дни. Вероятности ниже — **экспертная оценка, а не измеренная статистика**.

## Key Findings

### 1. Структура процессов (2025–2026)

**Big Tech.**
- **Meta.** Для E5 стандартный loop: 2 coding, 1 design, 1 behavioral; для E6 два design-раунда. В MLE-loop'ах design заменяется на 1–2 ML system design, где доминируют ranking и рекомендации. С октября 2025 Meta пилотирует AI-enabled coding: 60 минут в CoderPad с ассистентом (GPT-5, Claude Sonnet/Haiku, Gemini 2.5 Pro, Llama 4). По interviewing.io, он случайно заменяет один из двух coding-раундов, второй остаётся классическим без AI (Hello Interview), а в 2026 формат распространяют на все SWE-роли. По данным агрегаторов, behavioral теперь спрашивает, как вы используете AI, а часть ML design-раундов посвящена GenAI/RAG. Уровень (E5/E6) решают в основном design и behavioral.
- **Google.** Кандидат на Glassdoor (июль 2026) описывает recruiter, технические скрины (coding + ML theory) и onsite из четырёх раундов: DSA, ML system design, ML domain deep dive, Googleyness. На L6+ дизайн весит больше.
- **Amazon.** Leadership Principles оцениваются в каждом раунде, Bar Raiser имеет право вето. По агрегатору leetml, вопросы в отчётах кандидатов распределяются так: behavioral/LP 25%, general coding 23%, ML breadth 18%, ML application & design 17%, deep dive/ML depth 11%, ML coding 6%. Это лучший доступный прокси для пропорций тем.

**AI-лабы.**
- **Anthropic.** CodeSignal на 90 минут: по Teki (апрель 2026), одна задача на Python только со стандартной библиотекой разворачивается за 4 уровня; чаще всего это in-memory KV-база: SET/GET/DELETE → scans → TTL → сжатие/персистентность. По гайду коуча Sundeep Teki (17.04.2026), оценка идёт из 600 баллов, и обычно проходят те, кто набрал 520 и выше (как правило, это полностью пройденные 3 из 4 уровней), хотя даже 600 не гарантирует прохода; в обновлении от 07.06.2026 он пишет уже о 6 частях. Дальше идут live coding (поиск в интернете разрешён), ML-кодинг (attention, sampling, losses), отладка в духе «модель обучается, но не учится», system design и values-раунд, на котором отсеивают многих.
- **OpenAI.** В собственном interview guide OpenAI (цитата по prepare.sh) сказано, что в инженерных интервью ищут хорошо спроектированное решение, качественный код, оптимальную производительность и good test coverage. Кодинг практический, с «гейтами»: LRU+TTL, KV-store, интерпретатор. Отчёты кандидатов (октябрь 2025) описывают отладку мини-GPT с четырьмя внедрёнными багами. Встречается take-home или work trial.

**Русскоязычный рынок.**
- **Яндекс.** Секции перечислены на официальной странице: ML & Programming (ML-концепции на примере алгоритма, офлайн-метрики, алгоритмы), секция на код (обычно 2 задачи) и узкоспециализированная секция ML Special, которую предлагают опытным кандидатам (CV, NLP, RecSys, ASR/TTS, Classic ML), в том числе дизайн рексистемы: генерация кандидатов и ранжирование.
- **Т-Банк.** Официально для ML: алгоритмы, дизайн распределённых систем, общий ML и дизайн ML-систем, секции по 60 минут. На базовом ML спрашивают линейную и логистическую регрессию, SVM, kNN, RF, бустинг, PCA.
- **Авито.** В Senior DS Fast Track 2026 (career.avito.com): телефонное интервью и 2 технические секции, ML-теория+Python и ML System Design, о котором сказано: «Это самый важный этап, в рамках которого нужно будет спроектировать ML-решение для конкретной бизнес-задачи».
- **Сбер и Т-Банк.** По срезу Сеньорчика, в их вопросах лидируют LLM, у Авито — A/B-тесты.

**ОАЭ.** Данных мало, и это прямой пробел исследования. По Glassdoor:
- talabat: HR → 3 технических раунда → bar raiser. Пример вопроса: «код на Python для категоризации товара через LLM». В отчёте Senior DS (май 2025) финальный раунд с директором оказался часовым техническим кейсом.
- Careem: 4 раунда + ML take-home, bar raiser.
- G42: от 2 до 4 этапов. Директорский loop включал agentic AI и RAG.
- TII: проекты, презентация, панель.
- Presight (июль 2025): проекты, базовый ML, одна LeetCode easy–medium.

По Core42, noon (ML), банкам ENBD/FAB/ADCB отчётов о ML-интервью не найдено. Тезис prep-сайтов о «6+ раундах в G42» отчётами кандидатов не подтверждается.

### 2. Доля процессов с каждым типом раунда (оценка, %)

| Раунд | Big Tech | AI-лабы | ОАЭ | RU | Уверенность |
|---|---|---|---|---|---|
| Алгоритмы (LeetCode) | 95 | 55 | 75 | 95 | В/С |
| Практический/прогрессивный кодинг | 20 | 85 | 15 | 10 | С |
| ML-кодинг с нуля | 40 | 70 | 25 | 35 | С |
| ML breadth/теория | 70 | 60 | 85 | 95 | С |
| ML system design | 90 | 60 | 50 | 85 | В (BT/RU), Н (ОАЭ) |
| Общий system design | 35 | 70 | 40 | 40 | С |
| Behavioral/values | 100 | 90 | 70 | 50 | В |
| Project deep dive | 60 | 70 | 80 | 70 | С |
| Take-home | 5 | 30 | 30 | 10 | Н |
| AI-assisted coding | 40 | 20 | <5 | <5 | С (Meta), Н (прочие) |
| Research/paper | 10 | 40 | 30 | 10 | Н |

Для staff раунды почти те же, но design-раундов обычно два, behavioral ищет кросс-командное влияние, а иногда добавляется ещё один behavioral (в одном E6 MLE loop конца 2025 их было два).

### 3. Методика вероятностей
P(вопрос) = P(раунд/тема в процессе) × P(этот вопрос или близкий вариант | раунд). «Цикл» здесь — полный loop одной компании, от скрина до финала. Как получены цифры:
1. Доли раундов взяты из таблицы выше.
2. Условная вероятность внутри раунда оценена по числу независимых источников, где встречается вопрос: официальные страницы, отчёты Glassdoor/LeetCode/Blind, GitHub-сборники, prep-платформы. Также учтены частотные метки (на LeetCode Meta-tagged задачи 408, 680, 1249 имеют частоту 100% по данным агрегатора).
3. Базовая цифра — среднее по четырём группам. Множители в заголовке проекта (×BT/×Labs/×UAE/×RU) пересчитывают её под группу; в скобках указаны отдельные заметные отклонения.

Для алгоритмов вероятность относится к конкретной задаче или её близкому варианту; паттерн (любая задача на два указателя) встречается в 3–5 раз чаще. Уверенность: В — ≥3 независимых источника, С — 1–2 или косвенно, Н — экстраполяция. Варианты пересекаются, поэтому вероятности не складываются.

### 4. Почему такие доли тем
Кодинг и design занимают около 45% списка: они есть почти везде и решают исход. LLM-блок (125 вопросов) большой, потому что GenAI-вопросы проникли даже в классические loop'ы Meta, Сбера и Т-Банка. Behavioral — 30 вопросов, но с самыми высокими вероятностями.

## 500 вопросов по проектам
Формат: номер. вопрос ~P. Ядро — P≥15%.

### P1. Coding gym: алгоритмы и практический кодинг (1–70) · уверенность С · ×BT 1.2, ×Labs 0.6 (кроме 47–53: ×3), ×UAE 0.8, ×RU 1.1
1. Valid Palindrome II (≤1 удаление) ~10%
2. Minimum Remove to Make Valid Parentheses ~10%
3. Valid Word Abbreviation ~8%
4. Merge/Insert Intervals ~15%
5. Kth Largest Element (heap/quickselect) ~14%
6. Top K Frequent Elements/Words ~15%
7. K Closest Points to Origin ~9%
8. Subarray Sum Equals K (prefix sums) ~12%
9. Two Sum / 3Sum варианты ~12%
10. Longest Substring Without Repeating Characters ~10%
11. Minimum Window Substring ~7%
12. Number of Islands (BFS/DFS) ~13%
13. Binary Tree Right Side View / level order ~10%
14. Binary Tree Vertical Order Traversal ~7%
15. Lowest Common Ancestor (в т.ч. с parent) ~10%
16. Diameter of Binary Tree ~7%
17. Serialize/Deserialize Binary Tree ~6%
18. Course Schedule (topological sort) ~10%
19. Word Ladder ~6%
20. Clone Graph / Copy List with Random Pointer ~6%
21. Shortest Path in Binary Matrix ~6%
22. Dijkstra / Network Delay Time ~7%
23. Merge k Sorted Lists ~9%
24. LRU Cache (+TTL, +thread-safe) ~18%
25. LFU Cache ~4%
26. Random Pick with Weight ~9%
27. Basic Calculator II ~8%
28. Simplify Path ~5%
29. Nested List Weight Sum ~5%
30. Find Peak Element / binary search по ответу ~8%
31. Search in Rotated Sorted Array ~7%
32. Find Median from Data Stream ~8%
33. Sliding Window Maximum/Median ~6%
34. Max Consecutive Ones III ~6%
35. Product of Array Except Self ~6%
36. Group Anagrams ~6%
37. Trie: insert/search/autocomplete ~10%
38. Word Search (backtracking) ~6%
39. Subsets/Permutations/Combination Sum ~7%
40. Longest Palindromic Substring ~5%
41. Edit Distance ~7%
42. Longest Increasing Subsequence ~5%
43. Coin Change / knapsack ~6%
44. Decode String ~5%
45. Meeting Rooms II ~8%
46. Task Scheduler ~5%
47. Rate limiter (token bucket/sliding window) ~10%
48. In-memory KV store с TTL и snapshot, по уровням ~12% (Labs 35%)
49. SnapshotArray / Time-Based KV Store ~8%
50. Банковская система/БД по уровням (OOP, CodeSignal-стиль) ~8% (Anthropic ~70%)
51. Итераторы: flatten nested, peeking, IPv4/CIDR ~6%
52. Toy-интерпретатор/токенизатор выражений ~4%
53. Concurrency: producer-consumer, параллельный web crawler ~7%
54. Dot Product of Two Sparse Vectors ~8%
55. Reservoir sampling ~8%
56. Heavy hitters в потоке (count-min sketch) ~6%
57. Лог 10 ГБ: топ-10 URL при ограниченной памяти ~6% (RU 12%)
58. Скользящие статистики по потоку ~6%
59. Interval List Intersections ~6%
60. Alien Dictionary ~4%
61. Union-Find: Accounts Merge / компоненты ~6%
62. Rotate/Spiral Matrix ~5%
63. Битовые операции (single number, count bits) ~4%
64. Корректный binary search с граничными случаями ~6%
65. Оцените time/space сложность решения ~70%
66. Напишите тесты и edge cases к своему коду ~45%
67. AI-assisted: починить падающие тесты в незнакомом многофайловом репо ~20% (Meta 50%)
68. AI-assisted: добавить фичу в существующий код с ассистентом ~15%
69. Code review: найти баги в данном коде ~15%
70. Follow-up: ускорить наивное O(n²) решение ~40%

### P2. NumPy/PyTorch с нуля (71–115) · уверенность С · ×BT 0.8, ×Labs 2, ×UAE 0.6, ×RU 0.9
71. Scaled dot-product attention с маской ~25%
72. Multi-head attention (reshape по головам) ~18%
73. Корректные causal и padding маски ~15%
74. Transformer block (pre-LN, residual, MLP) ~12%
75. KV-cache + шаг декодирования ~12%
76. BPE: обучение и encode ~8%
77. Sampling: temperature, top-k, top-p ~12%
78. Beam search ~8%
79. Стабильный softmax / log-sum-exp ~20%
80. Cross-entropy с маской и label smoothing ~10%
81. Логрегрессия градиентным спуском ~22%
82. Линейная регрессия (closed form + GD) ~15%
83. K-means (+k-means++, пустые кластеры) ~20%
84. KNN с векторизованными расстояниями ~12%
85. Split дерева по Gini/entropy ~8%
86. Naive Bayes ~5%
87. Backprop двухслойного MLP вручную ~12%
88. Backprop через matmul и softmax ~8%
89. SGD momentum / Adam с bias correction ~8%
90. LayerNorm/BatchNorm forward (+backward) ~8%
91. Inverted dropout ~6%
92. Наивный Conv2d ~4%
93. ROC-AUC по скорам ~12%
94. Precision/recall/F1 и выбор порога ~12%
95. NDCG@k / MRR / MAP@k ~10% (RecSys 25%)
96. Matrix factorization / ALS ~6%
97. Two-tower c in-batch negatives ~6%
98. Training loop с нуля: dataloader, eval, checkpoint ~15%
99. Отладка: «запускается, но не учится» ~12%
100. Отладка трансформера с внедрёнными багами ~8% (Labs 25%)
101. RoPE ~5%
102. Char-level mini-GPT: объяснить обучение ~6%
103. Alias method / weighted sampling ~4%
104. Векторизовать цикл через broadcasting ~12%
105. Cosine top-k по эмбеддингам ~10%
106. Простой ANN: IVF-бакеты или LSH ~4%
107. Bootstrap CI для метрики ~6%
108. Онлайн mean/variance (Welford), streaming entropy ~5%
109. Gradient check конечными разностями ~4%
110. InfoNCE / contrastive loss ~5%
111. PCA через SVD ~6%
112. Gradient boosting на пнях ~4%
113. Forward LoRA-слоя ~4%
114. Int8-квантизация тензора (scale/zero-point) ~4%
115. FLOPs/сложность операций в PyTorch-файле ~5%

### P3. Классический ML и статистика (116–165) · уверенность В · ×BT 0.9, ×Labs 0.5, ×UAE 1.2, ×RU 1.4
116. Bias-variance: как диагностировать ~40%
117. Переобучение: признаки и лечение ~35%
118. L1 vs L2 (разреженность, байесовский взгляд) ~30%
119. Дисбаланс классов: метрики, веса, ресэмплинг, порог ~35%
120. Precision vs recall: когда что ~30%
121. ROC-AUC vs PR-AUC ~25%
122. Data leakage: примеры и поиск ~25%
123. Кросс-валидация, time/group split ~25%
124. Gradient boosting vs random forest ~30% (RU 50%)
125. XGBoost vs LightGBM vs CatBoost ~15% (RU 35%)
126. Random forest: bagging, OOB ~18%
127. Деревья: критерии, прунинг ~12%
128. Логрегрессия: loss, интерпретация коэффициентов ~25%
129. Предпосылки линрегрессии, мультиколлинеарность ~15%
130. SVM: margin, kernel trick ~10% (RU 20%)
131. KNN и проклятие размерности ~10%
132. Предположение Naive Bayes ~6%
133. K-means: ограничения, выбор k; GMM/DBSCAN ~12%
134. PCA vs t-SNE/UMAP ~15%
135. Кодирование категорий, утечка в target encoding ~18%
136. Пропуски в данных ~15%
137. Устойчивость к выбросам ~10%
138. Важность признаков: gain vs permutation vs SHAP ~15%
139. Калибровка (Platt, isotonic) и зачем она рекламе ~15%
140. MSE vs MAE vs Huber; log loss ~15%
141. Quantile regression (P90 времени доставки) ~6%
142. Generative vs discriminative ~8%
143. MLE vs MAP ~8%
144. p-value, ошибки I/II рода, мощность ~25%
145. ЦПТ и доверительные интервалы ~15%
146. Задача на формулу Байеса (тест на болезнь) ~10%
147. Вероятностные задачки (кости, монеты, матожидание) ~12%
148. Binomial/Poisson/exponential: где применять ~8%
149. Корреляция vs причинность, конфаундеры ~10%
150. Поправки на множественное тестирование ~8%
151. Bootstrap ~8%
152. AIC/BIC, путь регуляризации ~4%
153. Варианты градиентного спуска и learning rate ~20%
154. Выпуклые vs невыпуклые задачи ~6%
155. Тюнинг: grid/random/Bayesian/successive halving ~10%
156. Stacking/blending ~8%
157. Anomaly detection (isolation forest и др.) ~8%
158. Прогноз временных рядов: сезонность, лаги, утечки ~10% (UAE/RU 20%)
159. Semi-supervised и active learning ~6%
160. Шумные метки ~8%
161. Выбор модели при малых и больших данных ~10%
162. Интерпретируемость vs качество (банки, регуляторы) ~8% (банки 20%)
163. Survival analysis / отток ~5%
164. Метрика при асимметричной цене ошибок ~8%
165. Объясните модель нетехническому стейкхолдеру ~15%

### P4. Deep learning (166–200) · уверенность С · ×BT 1, ×Labs 1.3, ×UAE 1, ×RU 1.1
166. Backprop и chain rule ~20%
167. Затухание/взрыв градиентов ~20%
168. ReLU/GELU/SwiGLU ~12%
169. Инициализация Xavier/He ~10%
170. BatchNorm vs LayerNorm vs RMSNorm ~20%
171. Dropout на обучении и инференсе ~12%
172. SGD, momentum, Adam, AdamW ~20%
173. Warmup, cosine schedule ~12%
174. Зачем residual connections ~12%
175. fp16/bf16, loss scaling ~12%
176. Gradient clipping и accumulation ~10%
177. CNN: receptive field, pooling ~10% (CV 30%)
178. RNN/LSTM vs Transformer ~10%
179. Эмбеддинги и как их обучают (word2vec) ~15%
180. Contrastive learning (SimCLR, CLIP) ~10%
181. Transfer learning: что замораживать ~12%
182. Регуляризация в DL: аугментации, early stopping, weight decay ~12%
183. Loss = NaN или не падает: порядок отладки ~20%
184. Влияние batch size, large-batch training ~10%
185. Knowledge distillation ~10%
186. Квантизация и прунинг ~10%
187. Multi-task learning и веса лоссов ~8%
188. Focal loss ~6%
189. Inductive bias: attention vs свёртка ~5%
190. ViT ~6%
191. Autoencoder/VAE ~5%
192. Основы диффузионных моделей ~6%
193. Нестабильность GAN ~3%
194. Seq2seq и teacher forcing ~5%
195. Double descent / grokking ~3%
196. Память на обучении: веса, градиенты, состояния оптимизатора, активации ~15%
197. Activation checkpointing ~8%
198. Label smoothing ~5%
199. Градиент через softmax ~5%
200. Оценка помимо accuracy: робастность, калибровка ~8%

### P5. LLM: архитектура и претрейн (201–245) · уверенность С · ×BT 0.8, ×Labs 1.8, ×UAE 1.1, ×RU 1.2
201. Self-attention по шагам ~30%
202. Зачем делить на √d_k ~20%
203. Encoder-only vs decoder-only vs enc-dec ~20%
204. Позиционные кодирования: sinusoidal, learned, RoPE, ALiBi ~18%
205. KV-cache: зачем и формула памяти ~25%
206. MHA vs MQA vs GQA vs MLA ~15%
207. O(n²) attention и методы для длинного контекста ~18%
208. Идея FlashAttention ~15%
209. BPE/WordPiece/SentencePiece, размер словаря ~15%
210. Next-token vs MLM ~15%
211. Scaling laws (Kaplan, Chinchilla) ~12%
212. Оценка compute ≈ 6ND ~10%
213. Число параметров по конфигу ~10%
214. MoE: роутинг, балансировка ~12%
215. Данные для претрейна: дедуп, фильтры, классификаторы качества ~10%
216. Loss spikes, z-loss, QK-norm ~6%
217. Pre-LN vs post-LN ~8%
218. Роль FFN/SwiGLU ~6%
219. Weight tying ~4%
220. Perplexity и её ограничения ~12%
221. Расширение контекста (RoPE scaling, YaRN) ~6%
222. Sliding-window/sparse attention ~6%
223. SSM (Mamba) vs трансформеры ~5%
224. Галлюцинации: причины и меры ~20%
225. In-context learning, few-shot, CoT ~12%
226. Reasoning-модели и test-time compute ~12%
227. Обучение embedding-моделей, Matryoshka ~10%
228. Мультимодальная LLM: энкодер + проектор ~8%
229. Как декодинг влияет на качество ~12%
230. Контаминация бенчмарков ~6%
231. Синтетические данные ~8%
232. Data mixing/curriculum ~5%
233. Токенизация для арабского/русского ~6% (UAE/RU 15%)
234. Арабские LLM (Jais/Falcon): диалекты ~3% (UAE 20%)
235. Маленькая vs большая модель: цена/латентность ~15%
236. Дистилляция LLM ~10%
237. Catastrophic forgetting ~8%
238. Почему LLM плохо считают (токенизация) ~5%
239. Lost in the middle ~8%
240. Пайплайн обучения GPT end-to-end ~15%
241. Память при обучении LLM, checkpointing ~8%
242. FP8-обучение ~5%
243. Оценка качества base-модели ~8%
244. Prompt engineering, system prompts ~12%
245. Structured output / function calling (constrained decoding) ~10%

### P6. Post-training и fine-tuning (246–265) · уверенность С · ×BT 0.8, ×Labs 2, ×UAE 1, ×RU 1.2
246. RLHF: SFT → RM → PPO ~20%
247. DPO vs PPO ~18%
248. GRPO / RLVR ~10%
249. Reward hacking и KL-штраф ~10%
250. LoRA/QLoRA: ранг, куда ставить ~22%
251. Full FT vs PEFT vs промпт vs RAG: как выбрать ~25%
252. Качество и объём instruction-данных ~10%
253. Сбор preference-данных, согласие разметчиков ~6%
254. RLAIF / Constitutional AI ~6% (Anthropic 20%)
255. Alignment tax ~6%
256. Safety-тюнинг, отказы, red-teaming ~10%
257. Классификация: LLM vs BERT ~10%
258. Борьба с забыванием при FT ~6%
259. Continued pretraining на домене ~6%
260. Сравнение fine-tuned модели с бейзлайном ~12%
261. Переобучение в SFT: эпохи, packing ~5%
262. Reward model (Bradley-Terry) ~8%
263. Rejection sampling / best-of-n ~6%
264. Prompt-/prefix-tuning ~4%
265. Model merging ~3%

### P7. RAG, агенты, evals (266–300) · уверенность С · ×BT 0.9, ×Labs 1.2, ×UAE 1.3, ×RU 1.4
266. RAG-пайплайн end-to-end ~30%
267. Стратегии чанкинга ~18%
268. Выбор и дообучение эмбеддингов ~12%
269. Гибридный поиск BM25 + dense ~15%
270. Reranking: cross- vs bi-encoder ~15%
271. Устройство векторных БД: HNSW, IVF-PQ ~15%
272. Оценка RAG: retrieval-метрики + faithfulness ~22%
273. LLM-as-judge: смещения и калибровка ~15%
274. Golden eval set ~12%
275. Офлайн vs онлайн evals LLM-продукта ~12%
276. Меньше галлюцинаций в RAG: цитаты, grounding ~15%
277. Query rewriting / HyDE / multi-query ~8%
278. GraphRAG: когда ~5%
279. Длинный контекст vs RAG ~12%
280. Агенты: ReAct, цикл tool use ~15%
281. Сбои агентов, guardrails, лимит шагов ~10%
282. Multi-agent оркестрация ~6%
283. MCP и протоколы инструментов ~6%
284. Prompt injection и защита ~10%
285. PII во входах/выходах ~8% (банки 20%)
286. Модерация/guardrails-слой ~8%
287. Семантический кэш ~8%
288. Удешевление: роутинг small/large ~12%
289. Бюджет латентности чата (TTFT) ~10%
290. Чат-бот поддержки для банка/доставки ~12% (RU/UAE 25%)
291. Enterprise search с RAG и ACL ~10%
292. Code assistant ~6% (Labs 15%)
293. Evals для агента: success, траектории ~8% (Anthropic 20%)
294. MMLU, HumanEval и их ограничения ~8%
295. A/B-тест LLM-фичи ~10%
296. Улучшение по фидбеку 👍/👎 ~8%
297. Извлечение из документов (OCR+LLM) ~6%
298. Категоризация товаров с LLM ~8%
299. Мультиязычный RAG (ar/en/ru) ~4% (UAE/RU 12%)
300. Версионирование промптов, регрессионные тесты ~8%

### P8. LLM inference и serving (301–325) · уверенность С · ×BT 0.8, ×Labs 2, ×UAE 1, ×RU 1
301. Сколько GPU-памяти на 70B (веса + KV) ~15%
302. Continuous batching ~12%
303. PagedAttention/vLLM ~12%
304. Prefill vs decode, compute- vs memory-bound ~15%
305. TTFT, TPOT, throughput ~12%
306. INT8/INT4/FP8, AWQ/GPTQ ~15%
307. Speculative decoding ~12%
308. Tensor parallel на инференсе ~8%
309. KV-cache: квантизация, вытеснение, prefix caching ~8%
310. Автоскейлинг GPU, cold start ~8%
311. Мультитенантная платформа LLM serving ~10% (Labs 25%)
312. Batching vs латентность ~10%
313. Стриминг ответа ~5%
314. Arithmetic intensity / roofline ~6%
315. Стоимость 1M токенов ~8%
316. Multi-LoRA serving ~5%
317. Маленькая модель ради латентности ~8%
318. CPU vs GPU для классических моделей ~6%
319. TensorRT / torch.compile ~6%
320. Ограничения on-device ~4%
321. Балансировка между репликами ~6%
322. Rate limiting и справедливые токен-бюджеты ~5%
323. Наблюдаемость LLM serving ~6%
324. Сервис эмбеддингов в масштабе ~6%
325. Fallback при падении провайдера ~5%

### P9. Рекомендации, поиск, реклама (326–365) · уверенность В · ×BT 1.3, ×Labs 0.3, ×UAE 1, ×RU 1.3
326. Двухстадийная схема: candidate generation + ranking ~35%
327. Collaborative vs content-based ~20%
328. MF на implicit feedback ~12%
329. Two-tower retrieval, negative sampling ~18%
330. ANN-индекс для retrieval ~12%
331. Признаки ранжирования: user/item/context/cross ~20%
332. Wide&Deep, DCN, DeepFM ~10%
333. Sequential recs (SASRec) ~10%
334. Multi-task ranking и итоговый скор ~15%
335. Cold start пользователя и айтема ~25%
336. Explore/exploit, бандиты ~15%
337. Position bias, unbiased LTR ~12%
338. Pointwise/pairwise/listwise ~12%
339. NDCG/recall@k офлайн vs онлайн ~18%
340. Diversity, freshness, re-ranking ~12%
341. Feedback loops, popularity bias ~10%
342. CTR: калибровка, разреженные признаки, hashing ~15% (ads 40%)
343. Аукцион: eCPM = bid × pCTR ~8% (ads 30%)
344. Delayed conversions ~6%
345. Budget pacing ~4%
346. Поисковое ранжирование: query understanding, BM25 + LTR ~12%
347. Query autocomplete ~6%
348. Embedding-based retrieval в поиске ~8%
349. Real-time признаки, online learning ~8%
350. Негативные сигналы (hide, skip) ~6%
351. Долгосрочная ценность vs клики ~8%
352. Long-tail и разреженность ~6%
353. Interleaving ~5%
354. Counterfactual eval / IPS ~6%
355. Двусторонний маркетплейс ~8% (RU/UAE 15%)
356. Item-to-item / similar items ~10%
357. Рекомендации в push ~6%
358. Рестораны/продукты с учётом гео ~3% (UAE 15%)
359. Generative recs (semantic IDs) ~4%
360. LLM в recsys: признаки, reranking ~6%
361. Смешивание источников кандидатов ~6%
362. Масштабирование embedding-таблиц ~6%
363. Консистентность признаков train/serve ~8%
364. Fairness/экспозиция авторов ~4%
365. Бюджет латентности ранжирования, кэши ~8%

### P10. Портфель ML system design (366–395) · уверенность В (BT/RU), Н (ОАЭ) · ×BT 1.2, ×Labs 0.6, ×UAE 0.7, ×RU 1.1
366. Рекомендации видео/шортсов (YouTube/Reels) ~25% (Meta 45%)
367. Ранжирование новостной ленты ~20% (Meta 40%)
368. Система CTR-предсказания рекламы ~18%
369. Детекция вредного контента/спама ~15%
370. Поисковое ранжирование (e-com/web) ~15%
371. People You May Know ~10%
372. Real-time фрод в платежах ~15% (банки/RU 30%)
373. ETA доставки/поездки ~6% (UAE 20%)
374. Dynamic pricing/surge ~5%
375. Рекомендации на главной e-com ~12%
376. Модерация объявлений ~5% (Авито 20%)
377. Рекомендации событий ~5%
378. Visual search ~5%
379. LLM-ассистент/чат-бот (GenAI design) ~18%
380. Eval-платформа для релизов моделей ~8% (Labs 20%)
381. Предсказание оттока и удержание ~6%
382. Кредитный скоринг ~4% (банки 20%)
383. Прогноз спроса ~6% (RU/UAE 15%)
384. Голосовой ассистент/ASR ~3%
385. ML-typeahead ~6%
386. Оптимизация времени отправки уведомлений ~4%
387. Мониторинг/observability ML ~8%
388. Feature store ~8%
389. Training-платформа для 100 команд ~6% (staff 15%)
390. Платформа A/B-экспериментов ~6%
391. Разметка с human-in-the-loop ~6%
392. Сервис перевода ~3%
393. Anti-bot / угон аккаунтов ~4%
394. Фреймворк: требования → метрики → данные → признаки → модель → serving → мониторинг ~60%
395. Бизнес-цель → ML-задача и прокси-метрика ~35%

### P11. MLOps, инфраструктура, распределённое обучение (396–430) · уверенность С · ×BT 1, ×Labs 1.4, ×UAE 1, ×RU 1.1
396. Data vs tensor vs pipeline parallel ~20%
397. ZeRO/FSDP ~12%
398. All-reduce, ring, NCCL ~8%
399. Модель не влезает в одну GPU ~15%
400. Training-serving skew ~18%
401. Data drift vs concept drift, PSI/KS ~20%
402. Метрики мониторинга модели в проде ~18%
403. Online vs batch инференс ~15%
404. Shadow, canary, blue-green ~15%
405. Registry, версионирование, воспроизводимость ~10%
406. Feature store: offline/online, point-in-time ~12%
407. CI/CD и тесты для ML-кода и данных ~10%
408. Частота и триггеры переобучения ~12%
409. Оркестрация (Airflow/Kubeflow) ~6%
410. Kubernetes и шедулинг GPU ~6% (Ozon 15%)
411. Снижение латентности serving ~12%
412. Низкая утилизация GPU, узкое место в dataloader ~8%
413. Чекпоинты и отказоустойчивость длинного обучения ~8%
414. Стоимость GPU-кластера ~6% (staff 12%)
415. Версионирование данных, lineage ~6%
416. Валидация качества данных ~8%
417. Откат деградировавшей модели ~10%
418. Real-time признаки (Kafka/Flink) ~8%
419. Spark для признаков ~6%
420. Логирование предсказаний для обучения ~6%
421. Сжатие модели для прода ~6%
422. Multi-region, HA ~4%
423. Приватность, резидентность данных (PDPL/GDPR) ~4% (UAE 10%)
424. Обновление эмбеддингов, backfill ~4%
425. Трекинг экспериментов ~5%
426. Иерархия памяти GPU, H100 vs A100 ~5% (Labs 15%)
427. Профилирование обучения в PyTorch ~5%
428. Build vs buy ML-платформы ~5% (staff 15%)
429. SLA/SLO ML-сервисов ~6%
430. Общий SD: rate limiter/кэш/шортенер в масштабе ~20%

### P12. A/B-тесты и метрики (431–455) · уверенность С · ×BT 1, ×Labs 0.4, ×UAE 1.1, ×RU 1.4
431. A/B для новой модели ранжирования ~25%
432. Основная и guardrail-метрики ~20%
433. Размер выборки, мощность ~15%
434. Novelty/primacy ~8%
435. Сетевые эффекты, кластерная рандомизация ~8%
436. Peeking, последовательное тестирование ~8%
437. CUPED ~8% (RU 20%)
438. SRM ~6%
439. Офлайн-метрика выросла, онлайн упала: почему ~20%
440. Интерпретация незначимого результата ~8%
441. Множественные метрики ~6%
442. Долгие holdout ~4%
443. Switchback в маркетплейсах ~4% (UAE 12%)
444. Ratio-метрики, delta method ~5% (RU 12%)
445. Гетерогенный эффект ~4%
446. Бандиты vs A/B ~6%
447. Метрика успеха LLM-продукта ~8%
448. North-star для ленты/маркетплейса ~8%
449. Парадокс Симпсона ~5%
450. Bootstrap для метрик ~5%
451. t-test vs Mann-Whitney ~6%
452. Определения CTR, dwell, retention ~8%
453. После запуска метрики упали: отладка ~8%
454. Causal inference без A/B (diff-in-diff) ~5%
455. Заранее зафиксированные правила решения ~3%

### P13. SQL, Python, данные (456–470) · уверенность С · ×BT 0.7, ×Labs 0.8, ×UAE 1.6, ×RU 1.5
456. Оконные функции SQL ~12%
457. JOIN, агрегаты, когорты удержания ~10%
458. Top-N в группе ~8%
459. Генераторы/итераторы ~10%
460. GIL; threading vs multiprocessing vs asyncio ~10%
461. Мутабельные дефолты, ссылки, copy ~8%
462. Декораторы, контекст-менеджеры ~6%
463. Производительность pandas groupby/merge ~6%
464. Структуры данных для больших объёмов в памяти ~5%
465. Данные не влезают в память ~8%
466. Дедупликация в масштабе ~5%
467. Чистый, типизированный, протестированный Python ~6%
468. NumPy: broadcasting, views ~6%
469. Spark vs pandas, партиции, перекос ~5%
470. Идемпотентный пайплайн без дублей ~5%

### P14. Behavioral, staff leadership, deep dive (471–500) · уверенность В · ×BT 1.1, ×Labs 1, ×UAE 0.9, ×RU 0.7
471. Ваш самый значимый ML-проект (deep dive) ~75%
472. Самый сложный технический trade-off ~40%
473. Провал / инцидент в проде ~40%
474. Конфликт с коллегой/стейкхолдером ~40%
475. Не согласились с решением (disagree & commit) ~30%
476. Влияние без полномочий на несколько команд ~25% (staff 50%)
477. Как вы сузили неопределённую задачу ~25%
478. Менторинг ~25%
479. Приоритизация при жёстком дедлайне ~20%
480. Решение при неполных данных ~15%
481. Почему наша компания/миссия ~45% (Labs 80%)
482. Как вы используете AI-инструменты ~15% (Meta 35%)
483. Результат с измеримым эффектом ~25%
484. Customer obsession (LP Amazon) ~10% (Amazon 50%)
485. Задали техническую стратегию для орг ~12% (staff 35%)
486. Остановили выкатку неготовой модели ~10%
487. Упростили или закрыли проект ~8%
488. Сорванный дедлайн, урезание скоупа ~10%
489. Как приняли жёсткую критику ~12%
490. Трения с PM/DS/infra ~12%
491. Недавняя статья: о чём и чем понравилась ~10% (Labs/RU research 25%)
492. Взгляд на AI safety / responsible AI ~6% (Anthropic 60%)
493. Первые 90 дней ~8%
494. Deep dive: почему эта модель, какие абляции ~40%
495. Deep dive: как измерили эффект, A/B ~35%
496. Deep dive: что бы сделали иначе, что при 10× масштабе ~30%
497. Технический долг / миграция, которую вели ~10%
498. Платформа/абстракция, которой пользуются другие команды ~8% (staff 25%)
499. Найм и интервьюирование ~6%
500. Ваши вопросы интервьюеру, карьерные цели ~30%

## Details: практические проекты

| Проект | Что сделать руками | Результат | Вопросы |
|---|---|---|---|
| A. Coding gym | 25 задач по паттернам, таймер 20 мин, вслух; 2 прогрессивные задачи (KV-store, банк) за 90 мин; 1 сессия с AI-ассистентом на чужом репо | Шпаргалка паттернов | 1–70 |
| B. ML с нуля | Ноутбук без sklearn: логрег, k-means, KNN, MLP-backprop, AUC/NDCG, Adam, LayerNorm | 15 функций с тестами | 71–115 |
| C. Classic ML + статистика | Бустинг vs RF на табличных данных, утечка, калибровка, SHAP; 10 задач на вероятность | 1 страница выводов | 116–165 |
| D. GPT с нуля | nanoGPT-подобная модель: BPE, MHA, causal mask, RoPE, KV-cache, top-p; сломать и починить 4 бага | Генерация текста | 166–245, 71–80, 99–101 |
| E. Mini-alignment | LoRA-SFT маленькой модели + DPO на 1k пар (TRL) | Таблица до/после | 246–265 |
| F. RAG + evals | RAG по своим докам: гибридный поиск, reranker, golden set на 50 вопросов, LLM-judge, тест prompt injection | Отчёт по метрикам | 266–300 |
| G. LLM serving | vLLM: TTFT/TPOT при разных batch, AWQ, расчёт памяти 70B | Таблица latency/cost | 301–325 |
| H. RecSys | MovieLens: two-tower + GBDT/DCN ranking, NDCG@10, cold start | Рабочий пайплайн | 326–365, 95–97 |
| I. MLSD-портфель | 8 дизайнов по одному шаблону, по 45 мин: 366, 367, 368, 369, 372, 379, 370, 375 | 8 одностраничников | 366–395 |
| J. ML-платформа | Модель из H: FastAPI + MLflow registry + дрифт (PSI) + canary | Диаграмма + код | 396–430 |
| K. A/B + SQL | Симуляция A/B: мощность, CUPED, SRM, peeking; 10 SQL-задач на окна | Ноутбук | 431–470 |
| L. Story bank | 10 STAR-историй с метриками, разметка по LP/уровню | Таблица историй | 471–500 |

## Details: план на 30 дней (1–2 ч/день)
Ядро (P≥15%) — глубоко: ответ вслух за 2–3 минуты и решение руками. 8–14% — короткий ответ. Ниже 8% — карточка Anki на минуту. Повторения: день+1, +3, +7.

| День | Проект/фокус | Вопросы |
|---|---|---|
| 1 | Диагностика; MLSD-фреймворк; черновик главной истории | 394, 395, 471, 65, 66, 70, 24, 4 |
| 2 | A: массивы, строки, хэши | 1–12 |
| 3 | B: attention, softmax, логрег, k-means | 71–73, 79, 81, 83 |
| 4 | C: ядро глубоко, остальное карточками | 116–165 |
| 5 | A: деревья, графы, кэши | 13–30 |
| 6 | D: GPT часть 1 + KV-cache, sampling | 201–213, 74, 75, 77 |
| 7 | SR дней 1–5; A: прогрессивный кодинг | 31–50 |
| 8 | H: retrieval + ranking | 326–345 |
| 9 | I: дизайны 366, 367 | 366, 367, 394 |
| 10 | **Мок 1** (кодинг + MLSD), разбор ошибок | — |
| 11 | E: post-training | 246–265, 113 |
| 12 | F: RAG + evals | 266–300 |
| 13 | L: 8 STAR-историй | 471–490 |
| 14 | SR ядра 1–13; A: остаток | 51–70 |
| 15 | J/MLOps часть 1 | 396–415 |
| 16 | G: serving, расчёт памяти | 301–325 |
| 17 | **Мок 2** (ML-кодинг + GenAI design) | 379, 380, 266 |
| 18 | K: A/B + SQL | 431–458 |
| 19 | I: 368, 369, 372 + H часть 2 | 368, 369, 372, 346–365 |
| 20 | P4 DL + отладка обучения | 166–200, 99, 100 |
| 21 | SR; Python; остаток B карточками | 459–470, 84–115 |
| 22 | J часть 2 + дизайны платформы | 416–430, 387, 388 |
| 23 | I: e-com/поиск/PYMK + региональные задачи | 370, 371, 373–378, 381–386 |
| 24 | **Мок 3**: behavioral + deep dive | 491–500 |
| 25 | D часть 2: LLM карточками | 214–245 |
| 26 | Staff: платформа, стратегия, общий SD | 389–393, 428, 430, 476, 485, 498 |
| 27 | **Мок 4**: полный loop целевой компании | — |
| 28 | SR всех ошибок из моков | — |
| 29 | **Мок 5**: самая слабая зона | — |
| 30 | Лёгкий повтор ядра, логистика, отдых | — |

Если не хватает времени: пропускайте вопросы с P<8% (около 40% списка) и дни 21 и 25, проекты E и G сократите до чтения. Не сокращайте моки, дни 1, 9, 13 и story bank.

## Recommendations: отличия по группам и уровням

**Big Tech.** Ставка на скорость в LeetCode: 2 задачи за 45 минут по Meta-tagged спискам. Для Meta отработайте AI-enabled формат: сначала тесты, потом ассистент; оценивают не промптинг, а problem solving, качество кода, верификацию и коммуникацию. Нужны 4 заготовки MLSD: лента, Reels, реклама, модерация. Для Amazon — по 2 истории на каждый ключевой LP.

**AI-лабы.** Вместо LeetCode — прогрессивные OOP-системы на CodeSignal (проектируйте на расширение с первого уровня), ML-кодинг трансформера, отладка обучения, подготовленное «why Anthropic/OpenAI» и позиция по safety. Удвойте время на проекты D, E, G.

**ОАЭ.** Ожидайте меньше раундов, больше разбора проектов и прикладных кейсов (доставка, ETA, LLM-категоризация, арабский язык) и иногда take-home. В talabat и Careem есть bar raiser в стиле Amazon, так что LP-истории пригодятся. В вашем Notion-трекере «Job Search Tracker — Career Sprint 2027» есть роль SentraAI AI Engineer (Абу-Даби) с требованием production retrieval и года работы с LLM-продуктами, поэтому проекты F и G для неё в приоритете.

**RU-рынок.** Классический ML спрашивают въедливо: бустинги, метрики, A/B, CUPED. Секции по специализации в Яндексе и Т-Банке выбираются под ваш профиль. В Авито MLSD — главный этап. Алгоритмы уровня LeetCode Medium, иногда вопросы о внутренностях Python.

**Senior vs staff.** Раунды те же, меняется планка. Senior показывает, что сам довёл ML-проект до прода и сделал разумные trade-offs. Staff задаёт направление для нескольких команд, сам ведёт дизайн, считает стоимость GPU и требования compliance, говорит про системы систем и строит платформы для других. Если нет историй вида «я построил абстракцию, которой пользуются 5+ команд», безопаснее подаваться на senior.

## Caveats
- Публичной статистики частоты вопросов по всем собеседованиям не существует. Все 500 вероятностей — моя экспертная оценка по совокупности источников, без случайной выборки. По Meta/Google/Amazon она опирается на много отчётов, по ОАЭ — на единичные отчёты Glassdoor, в основном DS-ролей.
- Многое о структуре процессов взято с prep-сайтов (leetml, Hello Interview, interviewing.io, prachub, Deep-ML, Сеньорчик, Карьерник), у которых есть коммерческий интерес, и они расходятся в деталях: например, у Meta в MLE onsite называют то один ML design, то два. Официальные первоисточники есть только у Яндекса, Т-Банка, Авито и OpenAI.
- Форматы быстро меняются: AI-assisted раунды распространяются с конца 2025, а о распространении на все SWE-роли в 2026 сообщает interviewing.io, не сама Meta. Уточняйте состав loop у рекрутера: он часто заранее называет тип задачи.