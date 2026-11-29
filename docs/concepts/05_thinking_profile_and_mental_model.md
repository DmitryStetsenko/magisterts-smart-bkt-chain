# 🧠 CONCEPT-05: «Профіль Мислення та Ментальна Модель Учня» — 4-Рівнева Пост-Обробка та Візуалізація (`Сесія → Модуль → Курс → Міжкурсовий Портрет`)

> **ID концепції:** `CONCEPT-05`  
> **Статус:** `IMPLEMENTED` *(Етап 1 та Етап 2 повністю реалізовано в кодовій базі: `SBC-447..459` — 4-рівнева піраміда `SESSION → MODULE → COURSE → CROSS_COURSE` з Time Decay, `CohortItemAnalyzer` і візуалізацією в `apps/teacher`, `apps/student`, `apps/admin`)*  
> **Пов'язані документи:** [`CONCEPT-04`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/concepts/04_cognitive_diagnosis_and_competency_passport.md), [`Brainstorm 24`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/24_cognitive_diagnosis_post_processing_and_competency_passport.md)  
> **Пов'язані задачі:** `SBC-441`, `SBC-442`, `SBC-443`, `[BACKLOG-13]`, `SBC-439`  
> **Цільові модулі:** `packages/types`, `packages/ui`, `apps/api/src/domain/diagnosis/`, `BullMQ`, `apps/teacher`, `apps/student`, `apps/study`

---

## 🎯 1. Ключова ідея та проблема, яку вирішує концепція

У класичному режимі тестування платформа працює **локально на рівні однієї спроби**: учень здав завдання $\rightarrow$ отримав `isCorrect` $\rightarrow$ рушій `BktEngine` оновив ймовірність опанування навички $P(L_n)$. Це дає коректну оцінку *рівня засвоєння* окремої навички, але не розкриває **структуру мислення учня, природу його помилок та стійкі когнітивні особливості**.

На практиці двоє учнів із однаковим середнім результатом **75% ($P(L_n) \approx 0.78$)** можуть перебувати в діаметрально різних когнітивних станах:
- **Учень А** упевнено розуміє правила на тестах, проте відчуває труднощі при перенесенні концепції у код, або різко втрачає точність в останній третині довгої сесії через втому.
- **Учень Б** пише робочий код інтуїтивно, але припускається системних оман на рівні понять і повторює ту саму базову помилку в кількох наступних модулях курсу (ефект доміно).

**Суть `CONCEPT-05`** полягає в асинхронній неблокуючій **пост-обробці та візуалізації завершених відповідей на чотирьох рівнях масштабу**:
- **Рівень 1 (`SESSION`):** мікро-динаміка окремої сесії / тесту;
- **Рівень 2 (`MODULE`):** 360° тріангуляція та карта станів вузлів модуля;
- **Рівень 3 (`COURSE` — Етап 1 впровадження):** повна інтерактивна візуальна карта студента в межах конкретного курсу (ефект доміно по DAG + траєкторія еволюції);
- **Рівень 4 (`CROSS_COURSE` — Етап 2 розвитку):** надпредметний портрет студента поверх карт з різних курсів із механізмом старіння даних (`Time Decay`), що відокремлює особливості предмета від стійкого когнітивного стилю людини.

---

## 🏛️ 2. Архітектура: Чотирирівнева піраміда пост-обробки (`Map-Reduce` для освіти)

Пост-обробка спроєктована ієрархічно, щоб працювати **швидко та без перевантаження обчислень або LLM** навіть на сотнях і тисячах відповідей: кожен вищий рівень агрегує готові стислі вектори попереднього рівня, а не перечитує сирі логи з нуля.

```mermaid
flowchart TD
    RAW["Сирий потік після здачі<br/>(TaskAttempt[], Distractors, RUN_CODE, VM Errors, Telemetry, TRAINING/GRADED)"] --> L1

    subgraph L1 ["Рівень 1: Сесія / Окремий Тест (SESSION)"]
        direction LR
        S1["Динаміка тесту:<br/>Старт / Середина / Фініш"]
        S2["Кластери дистракторів<br/>(misconceptionTag)"]
        S3["Стратегія корекції<br/>(RUN_CODE / ретраї)"]
        S4["Індекс крихкості K_cons"]
    end

    L1 -->|"Агрегація по модальностях"| L2

    subgraph L2 ["Рівень 2: Модуль (MODULE)"]
        direction LR
        M1["360° Тріангуляція:<br/>Recognition × Execution × Articulation"]
        M2["Стани вузлів:<br/>CONSOLIDATED / FRAGILE / DISTORTED / UNFORMED"]
        M3["Knowing vs Doing + Автономність"]
    end

    L2 -->|"Вектори модулів"| L3

    subgraph L3 ["Рівень 3: Певний Курс — Етап 1 Візуалізації (COURSE)"]
        direction LR
        C1["Ефект доміно по DAG (Origin Gap)"]
        C2["Таймлайн еволюції по модулях"]
        C3["Інтерактивна карта студента (apps/teacher &amp; apps/student)"]
    end

    L3 -->|"Стислі карти з 2+ курсів + Time Decay"| L4

    subgraph L4 ["Рівень 4: Міжкурсовий Портрет — Етап 2 (CROSS_COURSE)"]
        direction LR
        X1["Когнітивний почерк vs Предмет"]
        X2["Перенесення мета-навичок"]
        X3["Мапа сильних модальностей і схильностей"]
    end

    L3 & L4 --> OUT["StudentMentalModelReportDto"]
```

---

## 🔀 3. Гнучка незалежність від модальностей (Чи потрібні есе?)

Ключовий інженерний принцип `CONCEPT-05`: **жоден окремий тип завдань (зокрема `TEXT_ESSAY`) не є обов'язковим** для запуску пост-обробки. Рушій автоматично оцінює доступне покриття (`ModalityCoverageDto`) і активує відповідні контури:

| Що є в пройденому тесті / модулі / курсі | Як будується **Профіль мислення** | Як реконструюється **Ментальна модель** | Обмеження (чесно фіксуються у звіті) |
| :--- | :--- | :--- | :--- |
| **Лише тести** (`CHOICE` only) | Індекс крихкості $K_{\text{cons}}$ (`Easy/Med/Hard`), крива втоми/розкачки, швидкість реакції, дельта `TRAINING/GRADED`. | **Кластеризація дистракторів:** виявлення повторюваних `misconceptionTag` у вибраних хибних варіантах. | Не розраховується процедурна вісь коду $P_{\text{proc}}$ (`Knowing vs Doing` = N/A). |
| **Лише код** (`CODE` only) | Стратегія налагодження через `RUN_CODE`, $K_{\text{cons}}$, темпоральна крива сесії, автономність `GRADED`. | Розподіл збоїв VM (`Syntax` vs `Edge Case` vs `Conceptual`), аналіз падінь на граничних тестах + `subConcept`. | Немає дистракторної та вербально-понятійної перевірки. |
| **Лише есе** (`TEXT_ESSAY` only) | Динаміка повноти пояснень у сесії, телеметрія самостійного формулювання, автономність. | Агрегація `keyConceptsCovered`, `missingConcepts` + **Batch LLM-аналіз** логічних зв'язків у відповідях. | Немає дистракторів та автоматичних тестів коду. |
| **Тести + Код** (`CHOICE + CODE`) | Повна **Матриця «Знаю vs Вмію»** ($P_{\text{decl}}$ vs $P_{\text{proc}}$) + усі темпоральні й стратегічні осі. | Поєднання дистракторних оман із помилками виконання коду та крайових кейсів. | Відсутня перевірка вербальної артикуляції (есе). |
| **Повний мікс** (`CHOICE + CODE + ESSAY`) | Усі 6 осей Профілю мислення + міжмодульна еволюція в часі. | **360° Тріангуляція (`Recognition × Execution × Articulation`):** повне виявлення «ілюзії компетентності» та вузлових оман. | Максимальна діагностична точність (`CONFIDENT_PROFILE`). |

---

## 🧩 4. Компонент А: «Профіль мислення учня» (6 вимірних осей)

Профіль мислення описує **динаміку роботи учня зі знаннями**, яка проявляється при аналізі серії відповідей.

### Вісь 1. Декларативно-процедурний баланс ($P_{\text{decl}}$ vs $P_{\text{proc}}$)
*(Активується за наявності як мінімум однієї декларативної та однієї процедурної модальності)*
- **$P_{\text{decl}}$:** результативність у `SINGLE_CHOICE`, `MULTIPLE_CHOICE`, `TEXT_ESSAY`.
- **$P_{\text{proc}}$:** результативність у `CODE` (VM-тести).
- Стан балансу: *Збалансований* ($|P_{\text{decl}} - P_{\text{proc}}| < 0.15$), *Теоретичний акцент* ($P_{\text{decl}} - P_{\text{proc}} \ge 0.20$), або *Практично-інтуїтивний* ($P_{\text{proc}} - P_{\text{decl}} \ge 0.20$).

### Вісь 2. Індекс узгодженості та крихкості знань (`Knowledge Consistency Index`, $K_{\text{cons}}$)
Порівняння успішності на завданнях різної глибини (`Easy`, `Medium`, `Hard`):
- Провал лише на `Hard` при пройдених `Easy/Medium` — **природна межа переносу**.
- Успіх на `Hard` при помилках на `Easy` по тій самій навичці («інверсія складності») знижує $K_{\text{cons}}$ і вказує на фрагментарність чи механічне запам'ятовування:

$$K_{\text{cons}} = 1 - \frac{\text{Кількість інверсій } (\text{Pass}_{\text{Hard}} \land \text{Fail}_{\text{Easy}})}{\max(1, \text{Кількість пар порівняння})}$$

### Вісь 3. Внутрішньосесійна темпоральна динаміка (`Intra-Session Curve`)
Хронологічний поділ відповідей сесії на **Старт** (~30%), **Середину** (~40%), **Фініш** (~30%):
1. **`STABLE_FOCUS`:** точність тримається в коридорі $\pm 10\%$.
2. **`FATIGUE_DROP` *(Втома)*:** високий старт і середина ($\ge 80\%$), але падіння $> 25\%$ на фініші при зростанні швидких описок ($P(S)$).
3. **`WARM_UP_LAG` *(Ефект розкачки)*:** помилки у перших 2–3 питаннях, далі стабільний вихід на $\ge 80\%$.

### Вісь 4. Стратегія подолання перешкод (`Error Recovery Strategy`)
- **`ITERATIVE_REFINEMENT`:** пауза після першої помилки, змістовна правка коду, прогрес тестів між прогонами `RUN_CODE` (`1/5 -> 3/5 -> 5/5`).
- **`TRIAL_AND_ERROR`:** швидкий перебір без суттєвої перебудови розв'язку.

### Вісь 5. Автономність знань ($\Delta_{\text{autonomy}}$: `TRAINING` vs `GRADED`)
Порівняння точності з відкритою підтримкою (`apps/study` + Сократ) і в закритому режимі (`Study Lock`): падіння в `GRADED` на $\ge 0.25$ виявляє залежність від контекстної опори («ефект конспекту»).

### Вісь 6. М'яка підказка стилю взаємодії (`Adaptive Interaction Style`)
Динамічний орієнтир для адаптації UI: *Системний дослідник*, *Практик-експериментатор*, *Швидкий імпульсивний виконавець*, *Збалансований*.

---

## 🗺️ 5. Компонент Б: «Ментальна модель учня» та Рівень Курсу

### 5.1. Стани вузлів Ментальної моделі (`Mental Model Node States`)

| Стан вузла | Умова діагностики | Педагогічний зміст |
| :--- | :--- | :--- |
| **`CONSOLIDATED`** *(Стійке)* | $P(L_n) \ge 0.85$, високий $K_{\text{cons}}$, відсутні повторювані омани, підтвердження в усіх доступних модальностях. | Надійна опора для складніших вузлів графа знань. |
| **`FRAGILE`** *(Крихке)* | Розбіжність між модальностями (*360° Тріангуляція*) або просідання на `Hard` / `GRADED` при добрих тестах. | **«Ілюзія компетентності»** або залежність від шаблонів/підказок. |
| **`DISTORTED`** *(Активна омана)* | $\ge 2$ повторень одного `misconceptionTag` у різних завданнях чи модулях. | Сформоване **стійке хибне правило**; потребує прямого розбору омани в `apps/study`. |
| **`UNFORMED`** *(Не сформовано)* | $P(L_n) < 0.45$, пропуск базових концептів у відповідях. | Потрібне базове введення теми з нуля. |

### 5.2. Макро-інсайти Модуля та Курсу
1. **360° Тріангуляція модуля (`Recognition × Execution × Articulation`):** зіставлення впізнавання (`CHOICE`), застосування (`CODE`) та вербального пояснення «чому» (`TEXT_ESSAY`).
2. **Крос-модульний «Ефект доміно» (`Prerequisite Domino`):** пошук вздовж ребер `Skill DAG` первинного проблемного вузла (`Origin Gap` із давнім статусом `FRAGILE` або `DISTORTED`), що спричиняє помилки в наступних модулях.
3. **Крива еволюції по курсу (`Learning Velocity & Shift`):** відстеження зближення *Knowing/Doing*, зростання автономності `GRADED/TRAINING` та зниження частки синтаксичних помилок (`SYNTAX`) від першого до останнього модуля.
4. **Гібридний LLM batch-аналіз:** на рівні курсу LLM отримує **лише стислі вектори модулів + DAG-ланцюг доміно + топ-3 кластери оман** (ніколи не 500 сирих відповідей!) для формулювання лаконічного `Root Cause` із детермінованим шаблонним fallback.

---

## 🎨 6. Специфікація Візуалізації в межах Одного Курсу (Етап 1 Реалізації)

Першим практичним етапом впровадження є візуальна карта студента **в межах конкретного курсу**, побудована за безрамковим стандартом **`M-FSD`** (`SBC-315`) на компонентах `@sbc/ui`:

1. **Блок 1 — Матриця «Профіль мислення»:**
   - двовісна діаграма/індикатор балансу **$P_{\text{decl}}$ vs $P_{\text{proc}}$** із точкою поточного профілю та чітким статусом;
   - міні-гістограма **Старт $\rightarrow$ Середина $\rightarrow$ Фініш** для миттєвого розпізнавання `FATIGUE_DROP` чи `WARM_UP_LAG`;
   - компактні плашки $K_{\text{cons}}$, стратегії налагодження та дельти `TRAINING / GRADED`.
2. **Блок 2 — Семантична «Карта ментальної моделі» курсу:**
   - інтерактивна сітка/граф модулів і навичок DAG, зафарбована не лише за відсотком BKT, а за **4 когнітивними станами** (`CONSOLIDATED` / `FRAGILE` / `DISTORTED` / `UNFORMED`);
   - при кліку на вузол `DISTORTED` відкривається кластер дистракторів (`misconceptionTag`, частота, типова помилка).
3. **Блок 3 — Підсвічений «Ланцюг доміно» (`Origin Gap`):**
   - візуальна зв'язка від базового вузла передумов (напр., Модуль 1) до поточних збоїв (Модулі 2–3) із прямою кнопкою-переходом у точний параграф `apps/study`.
4. **Блок 4 — Таймлайн еволюції по модулях:**
   - лінійна/смугова динаміка від Модуля 1 до Модуля $N$: зближення теорії й практики, автономності та автоматизації синтаксису.

### Розмежування UI для різних ролей
- **Кабінет викладача (`apps/teacher`):** повна діагностична панель (усі 4 блоки + індикатори покриття модальностей `ModalityCoverage`, рівень довіри вибірки `ConfidenceLevel`, `TRAINING/GRADED` дельта, `Root Cause`).
- **Кабінет учня (`apps/student`):** делікатна карта зростання («Де моя опора / Над чим попрацювати» + кнопки на `apps/study` + порада щодо ритму пауз). Жодних балів підозрілості чи стигматизуючих ярликів.

---

## 🌐 7. Рівень 4: Міжкурсовий Портрет Студента (`Cross-Course Portfolio` — Етап 2)

Маючи збережені векторні карти студента за **2 і більше різних курсів** (наприклад, *JavaScript*, *SQL/Бази даних*, *Алгоритми чи Англійська*), пост-обробка формує **надпредметний портрет студента** (`scope: 'CROSS_COURSE'`), що відкриває інформацію, недосяжну в межах жодного окремого курсу:

1. **Відокремлення предмета від когнітивного почерку (`Domain-Independent Cognitive Signature`):**
   - Якщо `FATIGUE_DROP` після 20 хв або `WARM_UP_LAG` повторюється в різних дисциплінах — це стійка особливість **індивідуального ритму концентрації** студента, а не складність одного курсу.
   - Якщо дисбаланс *Knowing vs Doing* виникає лише в одному предметі, а в інших усе збалансовано — локалізована предметна/синтаксична перешкода саме цього курсу.
2. **Вимірювання перенесення мета-навичок (`Meta-Learning Transfer`):**
   - Порівняння початкових стратегій між курсами в хронологічному порядку: наприклад, перехід від `TRIAL_AND_ERROR` у 1-му курсі до зрілого `ITERATIVE_REFINEMENT` уже на старті 2-го і 3-го курсів як доказ розвитку інженерного мета-вміння вчитися.
3. **Мапа когнітивних нахилів та сильних модальностей (`Cognitive Affinity Profile`):**
   - Зведення $P_{\text{decl}}$, $P_{\text{proc}}$ та 360° тріангуляції по всіх курсах висвітлює природно сильні сторони: *формально-алгоритмічне конструювання*, *логіко-тестовий аналіз* чи *вербально-концептуальна аргументація* — база для рекомендацій поглиблених треків або ролей у командних проєктах.
4. **Механізм «Старіння даних» (`Time Decay`) та етика змін:**
   - Старі курси (наприклад, піврічної давності) отримують експоненційно меншу вагу $w_c = \exp(-\lambda \cdot \Delta t)$ при побудові поточного міжкурсового портрета, щоб помилки початківця не тягнулися за студентом, який уже виріс.

---

## 🛡️ 8. Захист достовірності (`Sample Size Confidence Guard`)

| Обсяг даних у межах `scope` | Рівень впевненості | Правило відображення |
| :--- | :---: | :--- |
| **$N < 5$ спроб** (або $< 2$ завдань на вісь) | `INSUFFICIENT_DATA` | Лише факти по окремих відповідях. **Заборонено** будувати профіль мислення або втому. |
| **$5 \le N < 10$ спроб** або 1 модальність | `PRELIMINARY_SIGNAL` | Попередні сигнали з приміткою *«Профіль уточнюється в міру накопичення відповідей»*. |
| **$N \ge 10$ спроб** і $\ge 2$ модальності | `CONFIDENT_PROFILE` | Повний 6-вісний профіль, карта ментальної моделі, еволюція по курсу та участь у міжкурсовому портреті. |

---

## 📐 9. Контракти даних (`@sbc/types`)

```ts
export type DiagnosisScope = 'SESSION' | 'MODULE' | 'COURSE' | 'CROSS_COURSE';

export type MentalModelNodeState =
  | 'CONSOLIDATED'
  | 'FRAGILE'
  | 'DISTORTED'
  | 'UNFORMED';

export type SessionDynamicPattern =
  | 'STABLE_FOCUS'
  | 'FATIGUE_DROP'
  | 'WARM_UP_LAG'
  | 'INSUFFICIENT_DATA';

export type ProfileConfidenceLevel =
  | 'INSUFFICIENT_DATA'
  | 'PRELIMINARY_SIGNAL'
  | 'CONFIDENT_PROFILE';

export interface ModalityCoverageDto {
  choiceCount: number;
  codeCount: number;
  essayCount: number;
  supportsKnowingVsDoing: boolean;
  supports360Triangulation: boolean;
}

export interface StudentThinkingProfileDto {
  confidence: ProfileConfidenceLevel;
  sampleSize: number;
  coverage: ModalityCoverageDto;
  declarativeMastery: number | null;
  proceduralMastery: number | null;
  consistencyIndex: number; // K_cons [0..1]
  sessionDynamic: SessionDynamicPattern;
  errorRecoveryStrategy: 'ITERATIVE_REFINEMENT' | 'TRIAL_AND_ERROR' | 'MIXED' | 'UNKNOWN';
  trainingVsGradedDelta: number | null;
  adaptiveStyleHint: 'SYSTEMIC_READER' | 'PRACTICAL_EXPERIMENTER' | 'FAST_PACED' | 'BALANCED';
}

export interface MentalModelNodeDto {
  conceptKey: string;
  label: string;
  moduleId?: string;
  state: MentalModelNodeState;
  masteryProbability: number;
  misconceptionClusters: Array<{
    tag: string;
    occurrences: number;
    recommendedStudyUrl?: string;
  }>;
  dominantErrorLayer: 'SYNTAX' | 'EDGE_CASE' | 'CONCEPTUAL' | 'NONE';
}

export interface PrerequisiteDominoChainDto {
  originConceptKey: string;
  originModuleId: string;
  affectedDownstreamConcepts: string[];
  recommendedStudyUrl: string;
  explanation: string;
}

export interface CourseEvolutionTrajectoryDto {
  modulesTimeline: Array<{
    moduleId: string;
    moduleTitle: string;
    declarativeMastery: number | null;
    proceduralMastery: number | null;
    autonomyDelta: number | null;
    syntaxErrorShare: number;
  }>;
  knowingDoingGapTrend: 'CONVERGING' | 'STABLE' | 'DIVERGING' | 'INSUFFICIENT_DATA';
  syntaxAutomationTrend: 'IMPROVING' | 'STABLE' | 'INSUFFICIENT_DATA';
}

export interface CrossCourseCognitiveSignatureDto {
  coursesAnalyzed: Array<{
    courseId: string;
    courseTitle: string;
    lastActivityAt: string;
    timeDecayWeight: number; // exp(-lambda * dt)
    knowingDoingBias: 'THEORY' | 'PRACTICE' | 'BALANCED' | 'UNKNOWN';
    dominantDynamic: SessionDynamicPattern;
  }>;
  persistentSessionPattern: SessionDynamicPattern; // Спільний патерн крізь курси
  metaLearningTransfer: 'POSITIVE_GROWTH' | 'STABLE' | 'INSUFFICIENT_DATA';
  dominantModalityAffinity: 'ALGORITHMIC_PRACTICAL' | 'CONCEPTUAL_ANALYTICAL' | 'VERBAL_REASONING' | 'BALANCED';
}

export interface StudentMentalModelReportDto {
  studentId: string;
  courseId?: string; // undefined для scope = 'CROSS_COURSE'
  scope: DiagnosisScope;
  scopeTargetId?: string;
  generatedAt: string;
  thinkingProfile: StudentThinkingProfileDto;
  mentalModelNodes: MentalModelNodeDto[];
  dominoChains?: PrerequisiteDominoChainDto[];
  evolutionTrajectory?: CourseEvolutionTrajectoryDto;
  crossCourseSignature?: CrossCourseCognitiveSignatureDto;
  rootCauseSummary: string;
  nextStudyLinks: Array<{ title: string; url: string }>;
}
```

---

## 🔄 10. Механізм роботи при скиданні прогресу (`Progress Reset Semantics`)

Оскільки скидання прогресу (`reset-skill` студента або `reset/:studentId?courseSlug=...` викладача/демо) фізично видаляє поточні записи `Submission`, `BktHistory`, `BktState` та `TelemetrySession`, пост-обробка і портрет студента функціонують за суворим протоколом узгодження поточного стану й історії ремедіації:

### 10.1. Синхронна узгодженість поточної карти (`Rule 1`)
- Під час **будь-якого** скидання прогресу:
  1. У `reset-skill` обов'язково очищуються також `TelemetrySession` цієї навички (усунення сирітських телеметричних сесій без `BktHistory`).
  2. Кешовані знімки `StudentDiagnosisSnapshot` для відповідної навички, модуля чи курсу **видаляються або ставляться на негайний перерахунок**, щоб актуальна візуалізація ніколи не суперечила обнуленому $P(L_n)$.
  3. Для рівня 4 (`CROSS_COURSE`) у черзі `BullMQ` тригериться фоновий перерахунок надпредметного портрета.

### 10.2. Два режими скидання: Навчальне перепроходження vs Чисте Demo (`?mode=remediation | hard`)
| Режим скидання | Де використовується | Що відбувається з поточним BKT і картою курсу | Що зберігається для таймлайну еволюції |
| :--- | :--- | :--- | :--- |
| **`remediation`** *(за замовчуванням)* | Самостійне повернення учня до теорії (`STUDENT_SKILL_RESET`) або призначення перездачі викладачем (`TEACHER_MODULE_REVOKED`). | Поточні `BktState`, `BktHistory`, `Submission`, `TelemetrySession` та поточний `StudentDiagnosisSnapshot` **обнуляються** — учень починає новий раунд з чистого аркуша. | Перед `deleteMany` у `StudentActivityLog.payload` фіксується компактний знімок **`archiveBeforeReset`** (`pMastery`, `attemptsCount`, `dominantMisconceptions`, `knowingVsDoingGap`). Це зберігає для викладача й дисертації історію раундів ремедіації (`Round #1 -> Study -> Round #2`). |
| **`hard`** | Скидання для демонстрацій (`UserProfileDrawer`), адмін-очищення та автотестів Playwright E2E. | Поточні таблиці BKT, телеметрія та `StudentDiagnosisSnapshot` **видаляються**. | Архівні записи скидань `StudentActivityLog` для даного курсу/учня теж очищуються — профіль залишається абсолютно стерильним. |

---

## 🗺️ 11. Поетапний шлях впровадження

1. **Етап 1 — Візуалізація та пост-обробка в рамках одного курсу (`SESSION → MODULE → COURSE`):**
   - реалізація доменних аналізаторів у `apps/api/src/domain/diagnosis/` та REST-ендпоінта звіту по курсу;
   - побудова 4-блокового візуального віджета карти студента (Профіль мислення, Карта ментальної моделі за DAG, Ланцюг доміно, Таймлайн еволюції) у `@sbc/ui`, `apps/teacher` та `apps/student`.
2. **Етап 2 — Міжкурсовий портрет студента (`CROSS_COURSE`):**
   - агрегатор поверх збережених звітів курсів із `Time Decay`;
   - глобальна сторінка/секція когнітивного портрета студента за весь період навчання та перенесення мета-навичок.
