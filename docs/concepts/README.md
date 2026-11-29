# 📚 Реєстр Концепцій Платформи Smart-BKT-Chain (`Concept Registry`)

Цей каталог містить **верифіковані, архітектурно та педагогічно обґрунтовані концепції** платформи **Smart-BKT-Chain**.

> [!NOTE]
> **Розмежування `docs/brainstorm/` та `docs/concepts/`:**
> - У [`docs/brainstorm/`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/README.md) фіксуються повні протоколи мозкових штурмів, пошукові гіпотези, альтернативні варіанти та критичні дискусії без купюр.
> - У **`docs/concepts/`** потрапляють лише **відфільтровані, практично застосовні концепції**, що пройшли перевірку на реалістичність, низький рівень хибних спрацювань і технологічну сумісність із монорепозиторієм.

---

## 🗂️ Реєстр Концепцій

| ID | Документ | Статус | Область / Модуль | Ключова суть та практична цінність | Пов'язані задачі |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **`CONCEPT-01`** | [`01_telemetry_weighted_bkt.md`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/concepts/01_telemetry_weighted_bkt.md) | `ACTIVE_CORE` | `apps/api/src/domain/bkt/` | Динамічне масштабування параметрів BKT $P(G)$ та $P(S)$ через інтегральний коефіцієнт довіри сесії на основі поведінкової телеметрії. | `SBC-172`, `SBC-225`, `SBC-372` |
| **`CONCEPT-02`** | [`02_neural_telemetry_ai.md`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/concepts/02_neural_telemetry_ai.md) | `R_AND_D_VISION` | `Event Stream` / `ML Pipeline` | Довгострокова стратегія мультимодальної нейромережі для формування вектора $\mathbf{V}_{\text{eval}}$ (`Correctness`, `Authenticity`, `Confidence`) поверх зібраних датасетів. | `SBC-116`, `[EP-BKT]` |
| **`CONCEPT-03`** | [`03_ai_technologies_personalization.md`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/concepts/03_ai_technologies_personalization.md) | `ACTIVE_CORE` | `apps/api` + `apps/study` + `apps/student` | Зведена гібридна ШІ-архітектура платформи (BKT, Sequencer, Tier 1–3 NLP/LLM Judge, Socratic AI, Behavioral Telemetry) під тему магістерської дисертації. | `SBC-296`, `SBC-303`, `[EP-MS]` |
| **`CONCEPT-04`** | [`04_cognitive_diagnosis_and_competency_passport.md`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/concepts/04_cognitive_diagnosis_and_competency_passport.md) | `ADOPTED_SPEC` | `apps/api/src/domain/diagnosis/` + `apps/teacher` + `apps/student` + `apps/admin` | **Прикладна Когнітивна Діагностика Пост-Фактум (CDM):** матриця «Знаю vs Вмію», профіль Блума, Root Cause кластери помилок із посиланням на `apps/study`, 3-шаровий «Цифровий паспорт компетентностей» («діагноз за 15 секунд»), еволюція прогонів коду та когортний аудит контенту (`SBC-313`). | `SBC-439`, `[BACKLOG-12]`, `SBC-313`, `SBC-311` |
| **`CONCEPT-05`** | [`05_thinking_profile_and_mental_model.md`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/concepts/05_thinking_profile_and_mental_model.md) | `ADOPTED_SPEC` | `apps/api/src/domain/diagnosis/` + `@sbc/types` + `apps/teacher` + `apps/student` | **Профіль Мислення та Ментальна Модель Учня (Ієрархічна Пост-обробка відповідей):** 3-рівнева піраміда (`Сесія` $\rightarrow$ `Модуль` $\rightarrow$ `Весь курс`), матриця гнучкості за модальностями (`CHOICE` / `CODE` / `ESSAY` / мікс), 6 осей профілю мислення, стани вузлів (`CONSOLIDATED` / `FRAGILE` / `DISTORTED` / `UNFORMED`), 360° тріангуляція, крос-модульний «Ефект доміно» за DAG, крива еволюції та `Sample Size Confidence Guard`. | `SBC-441`, `SBC-442`, `[BACKLOG-13]`, `SBC-439` |

---

## 🔄 Життєвий цикл та статуси концепцій

- **`ACTIVE_CORE`** — концепція повністю або в ключовому обсязі реалізована в продакшен-коді платформи і є частиною базового ядра.
- **`ADOPTED_SPEC`** — практична прикладна концепція, схвалена до інженерного впровадження на основі наявних даних системи (має конкретний беклог/задачу).
- **`IN_DEVELOPMENT`** — концепція перебуває в активній фазі кодингу та тестування.
- **`R_AND_D_VISION`** — стратегічний науково-дослідний вектор (майбутні етапи або дисертаційні розширення, що потребують накопичення емпіричної вибірки).
- **`DEPRECATED`** — застарілий підхід або відхилена гіпотеза (залишається в реєстрі для прозорості архітектурних рішень).

---

## ✅ Правила внесення нових концепцій до реєстру

1. **Критерій застосовності (High-ROI First):** кожна концепція має відповідати на запитання *«Які конкретні дані ми вже маємо або легко отримуємо, і як це покращує навчання чи роботу викладача?»*.
2. **Оцінка ризиків (False-Positive Guardrails):** обов'язково фіксуються межі застосування — які механізми не варто вмикати через шум або негативний вплив на UX учня.
3. **Прив'язка до монорепозиторію:** мають бути вказані цільові доменні модулі (`apps/api`, `@sbc/types`, `@sbc/ui`, портали) та пов'язані задачі в [`docs/tasks/registry.md`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/tasks/registry.md).
