# 🧠 CONCEPT-05: «Профіль Мислення та Ментальна Модель Учня» через Ієрархічну Пост-Обробку Відповідей

> **ID концепції:** `CONCEPT-05`  
> **Статус:** `ADOPTED_SPEC` *(оновлено: додано матрицю незалежності від модальностей та 3-рівневу піраміду Тест $\rightarrow$ Модуль $\rightarrow$ Весь курс)*  
> **Пов'язані документи:** [`CONCEPT-04`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/concepts/04_cognitive_diagnosis_and_competency_passport.md), [`Brainstorm 24`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/24_cognitive_diagnosis_post_processing_and_competency_passport.md)  
> **Пов'язані задачі:** `SBC-441`, `[BACKLOG-13]`, `SBC-439`  
> **Цільові модулі:** `packages/types`, `apps/api/src/domain/diagnosis/`, `BullMQ`, `apps/teacher`, `apps/student`, `apps/study`

---

## 🎯 1. Ключова ідея та проблема, яку вирішує концепція

У класичному режимі тестування платформа працює **локально на рівні однієї спроби**: учень здав завдання $\rightarrow$ отримав `isCorrect` $\rightarrow$ рушій `BktEngine` оновив ймовірність опанування навички $P(L_n)$. Це дає коректну оцінку *рівня засвоєння* окремої навички, але не розкриває **структуру мислення учня та причинно-наслідкові зв'язки між його помилками**.

На практиці двоє учнів із однаковим середнім результатом **75% ($P(L_n) \approx 0.78$)** можуть перебувати в діаметрально різних когнітивних станах:
- **Учень А** упевнено розуміє правила на тестах, проте відчуває труднощі при перенесенні концепції у код, або різко втрачає точність в останній третині довгої сесії через втому.
- **Учень Б** пише робочий код інтуїтивно, але припускається системних оман на рівні понять і повторює ту саму базову помилку в кількох наступних модулях курсу (ефект доміно).

**Суть `CONCEPT-05`** полягає у неблокуючій асинхронній **пост-обробці завершених відповідей на трьох рівнях масштабу** (**Сесія/Тест $\rightarrow$ Модуль $\rightarrow$ Весь курс**), яка реконструює:
1. **Профіль мислення (`Thinking Profile`)** — *як* учень опрацьовує матеріал, реагує на складність, виправляє помилки, утримує увагу та еволюціонує протягом курсу.
2. **Ментальну модель (`Mental Model`)** — *яка саме структура знань, сліпих зон і системних оман* сформована в учня на рівні теми, модуля та міжмодульних зв'язків графа знань (`Skill DAG`).

---

## 🏛️ 2. Архітектура: Трирівнева піраміда пост-обробки (`Map-Reduce` для освіти)

Пост-обробка спроєктована ієрархічно, щоб працювати **ефективно та без перевантаження обчислень або LLM** навіть на сотнях відповідей за семестр: кожен вищий рівень агрегує стислі вектори попереднього рівня, а не перечитує сирі логи з нуля.

```mermaid
flowchart TD
    RAW["Сирий потік після здачі<br/>(TaskAttempt[], Distractors, RUN_CODE, VM Errors, Telemetry, TRAINING/GRADED)"] --> L1

    subgraph L1 ["Рівень 1: Сесія / Окремий Тест (Micro-Post-Processing)"]
        direction LR
        S1["Динаміка тесту:<br/>Старт / Середина / Фініш"]
        S2["Кластери дистракторів<br/>(misconceptionTag)"]
        S3["Стратегія корекції<br/>(RUN_CODE / ретраї)"]
        S4["Індекс крихкості K_cons<br/>(Easy vs Hard)"]
    end

    L1 -->|"Агрегація по модальностях (CHOICE + CODE + ESSAY)"| L2

    subgraph L2 ["Рівень 2: Модуль (Module Diagnosis Vector)"]
        direction LR
        M1["360° Тріангуляція:<br/>Recognition × Execution × Articulation"]
        M2["Стани вузлів моделі:<br/>CONSOLIDATED / FRAGILE / DISTORTED / UNFORMED"]
        M3["Knowing vs Doing<br/>+ Автономність TRAINING/GRADED"]
    end

    L2 -->|"Стислий JSON-вектор модуля (без 500 сирих спроб)"| L3

    subgraph L3 ["Рівень 3: Весь Курс (Course Holistic Profile)"]
        direction LR
        C1["Ефект доміно по DAG:<br/>пошук першопричини Origin Gap"]
        C2["Крива еволюції учня:<br/>зсув Knowing/Doing, синтаксис, автономність"]
        C3["Опціональний LLM Batch-синтез<br/>поверх векторів модулів і топ-помилок"]
    end

    L3 --> OUT["StudentMentalModelReportDto (scope: SESSION | MODULE | COURSE)"]
    OUT --> T["apps/teacher: Глибока діагностика"]
    OUT --> ST["apps/student: Конструктивна ремедіація + Study Links"]
    OUT --> SEQ["TaskSequencer: Адаптація наступного модуля"]
```

---

## 🔀 3. Гнучка незалежність від модальностей (Чи потрібні есе?)

Ключовий інженерний принцип `CONCEPT-05`: **жоден окремий тип завдань (зокрема `TEXT_ESSAY`) не є обов'язковим** для запуску пост-обробки. Діагностичний рушій автоматично визначає доступне покриття модальностей (`ModalityCoverage`) і активує відповідні аналітичні контури:

| Що є в пройденому тесті / модулі | Як будується **Профіль мислення** | Як реконструюється **Ментальна модель** | Обмеження (чесно фіксуються у звіті) |
| :--- | :--- | :--- | :--- |
| **Лише тести** (`CHOICE` only) | Індекс крихкості $K_{\text{cons}}$ (`Easy/Med/Hard`), крива втоми/розкачки, швидкість реакції, дельта `TRAINING/GRADED`. | **Кластеризація дистракторів:** виявлення повторюваних `misconceptionTag` у вибраних хибних варіантах. | Не розраховується процедурна вісь коду $P_{\text{proc}}$ (`Knowing vs Doing` позначається як N/A). |
| **Лише код** (`CODE` only) | Стратегія налагодження через `RUN_CODE`, $K_{\text{cons}}$, темпоральна крива сесії, автономність `GRADED`. | Розподіл збоїв VM (`Syntax` vs `Edge Case` vs `Conceptual`), аналіз падінь на граничних тестах + `subConcept`. | Немає дистракторної та вербально-понятійної перевірки. |
| **Лише есе** (`TEXT_ESSAY` only) | Динаміка повноти пояснень у сесії, телеметрія самостійного формулювання, автономність. | Агрегація `keyConceptsCovered`, `missingConcepts` + **Batch LLM-аналіз** логічних зв'язків у відповідях. | Немає дистракторів та автоматичних тестів коду. |
| **Тести + Код** (`CHOICE + CODE`) | Повна **Матриця «Знаю vs Вмію»** ($P_{\text{decl}}$ vs $P_{\text{proc}}$) + усі темпоральні й стратегічні осі. | Поєднання дистракторних оман із помилками виконання коду та крайових кейсів. | Відсутня перевірка вербальної артикуляції (есе). |
| **Повний мікс** (`CHOICE + CODE + ESSAY`) | Усі 6 осей Профілю мислення + міжмодульна еволюція в часі. | **360° Тріангуляція (`Recognition × Execution × Articulation`):** повне виявлення «ілюзії компетентності» та вузлових оман. | Максимальна діагностична точність (`CONFIDENT_PROFILE`). |

---

## 🧩 4. Компонент А: «Профіль мислення учня» (6 вимірних осей)

Профіль мислення описує **процес роботи учня зі знаннями**, який проявляється при зіставленні серії відповідей.

### Вісь 1. Декларативно-процедурний баланс ($P_{\text{decl}}$ vs $P_{\text{proc}}$)
*(Активується за наявності як мінімум однієї декларативної та однієї процедурної модальності)*
- **$P_{\text{decl}}$:** результативність у `SINGLE_CHOICE`, `MULTIPLE_CHOICE`, `TEXT_ESSAY`.
- **$P_{\text{proc}}$:** результативність у `CODE` (VM-тести).
- Стан балансу:
  - *Збалансований:* $|P_{\text{decl}} - P_{\text{proc}}| < 0.15$.
  - *Теоретичний акцент:* $P_{\text{decl}} - P_{\text{proc}} \ge 0.20$ $\rightarrow$ учень формулює правила, проте потребує мостиків переходу в код (задачі *Parsons* / `Easy Code`).
  - *Практично-інтуїтивний:* $P_{\text{proc}} - P_{\text{decl}} \ge 0.20$ $\rightarrow$ пише робочий код інтуїтивно, але варто закріпити понятійний апарат у `apps/study`.

### Вісь 2. Індекс узгодженості та крихкості знань (`Knowledge Consistency Index`, $K_{\text{cons}}$)
Порівняння успішності на завданнях різної когнітивної глибини (`Easy`, `Medium`, `Hard`):
- Провал лише на `Hard` при пройдених `Easy/Medium` — **природна межа переносу** (потрібна практика крайових умов).
- Успіх на `Hard` за умови помилок на `Easy` по тій самій навичці («інверсія складності») знижує $K_{\text{cons}}$:

$$K_{\text{cons}} = 1 - \frac{\text{Кількість інверсій } (\text{Pass}_{\text{Hard}} \land \text{Fail}_{\text{Easy}})}{\max(1, \text{Кількість пар порівняння})}$$

Низьке $K_{\text{cons}}$ свідчить про **фрагментарність або завченість шаблонів** замість стійкої базової опори.

### Вісь 3. Внутрішньосесійна темпоральна динаміка (`Intra-Session Curve`)
Хронологічний поділ відповідей завершеного тесту/сесії на три відрізки: **Старт** (~30%), **Середина** (~40%), **Фініш** (~30%):
1. **`STABLE_FOCUS`:** точність тримається рівно в коридорі $\pm 10\%$.
2. **`FATIGUE_DROP` *(Втома)*:** старт і середина сильні ($\ge 80\%$), на фініші падіння $> 25\%$ при зростанні швидких описок ($P(S)$) $\rightarrow$ сигнал розбивати роботу паузами.
3. **`WARM_UP_LAG` *(Ефект розкачки)*:** помилки концентруються у перших 2–3 питаннях, далі вихід на $\ge 80\%$ $\rightarrow$ `TaskSequencer` може відкривати сесію 1–2 розігріваючими задачами рівня `Easy`.

### Вісь 4. Стратегія подолання перешкод (`Error Recovery Strategy`)
Аналіз поведінки **після першої невдачі**:
- **`ITERATIVE_REFINEMENT`:** когнітивна пауза після збою, змістовна правка коду, прогресія тестів між прогонами `RUN_CODE` (`1/5 -> 3/5 -> 5/5`).
- **`TRIAL_AND_ERROR`:** швидкий хаотичний перебір без осмисленої зміни структури або послідовне проклацування всіх варіантів.

### Вісь 5. Автономність знань ($\Delta_{\text{autonomy}}$: `TRAINING` vs `GRADED`)
Порівняння точності по тих самих темах із відкритою підтримкою (`apps/study` + Сократ) і в закритому режимі (`Study Lock`):
- $|\text{Acc}_{\text{TRAINING}} - \text{Acc}_{\text{GRADED}}| \le 0.12$ $\rightarrow$ знання **автономні**.
- Падіння у `GRADED` на $\ge 0.25$ $\rightarrow$ сильна залежність від контекстної опори («ефект конспекту»).

### Вісь 6. М'яка підказка стилю взаємодії (`Adaptive Interaction Style`)
Нефіксований орієнтир для адаптації UI (перераховується після нових модулів): *Системний дослідник*, *Практик-експериментатор*, *Швидкий імпульсивний виконавець*, *Збалансований*.

---

## 🗺️ 5. Компонент Б: «Ментальна модель учня» та Крос-Модульна Діагностика

### 5.1. Локальні джерела: Дистрактори + Помилки коду/тексту
- **Кластеризація дистракторів:** кожен неправильний варіант тесту несе `misconceptionTag`. Повторення одного тегу в **$\ge 2$ різних завданнях** перетворює поодиноку помилку на виявлену **активну вузлову оману**.
- **Природа збоїв у коді та есе:** поділ на `SYNTAX` (брак автоматизму запису), `EDGE_CASE` (непокриті крайові умови при вірній ідеї) та `CONCEPTUAL` (викривлена модель механізму або `missingConcepts` в есе).

### 5.2. Стани вузлів Ментальної моделі (`Mental Model Node States`)

| Стан вузла | Умова діагностики | Педагогічний зміст |
| :--- | :--- | :--- |
| **`CONSOLIDATED`** *(Стійке)* | Високе $P(L_n) \ge 0.85$, високий $K_{\text{cons}}$, відсутність повторюваних оман; підтвердження в усіх доступних модальностях. | Надійна опора для наступних тем графа знань. |
| **`FRAGILE`** *(Крихке)* | Розбіжність між модальностями (*360° Тріангуляція*) або просідання на `Hard` / `GRADED` при добрих тестах. | **«Ілюзія компетентності»** або залежність від підказок/шаблонів. |
| **`DISTORTED`** *(Активна омана)* | $\ge 2$ повторень одного `misconceptionTag` у різних завданнях чи модулях. | Стійке хибне правило в голові; потребує прямого розбору омани в `apps/study`. |
| **`UNFORMED`** *(Не сформовано)* | Низьке $P(L_n) < 0.45$, хаотичні помилки, пропуск базових концептів. | Потрібне базове пояснення з нуля. |

### 5.3. Унікальні інсайти на масштабі Модуля та Всього Курсу
Коли зібрано **всі відповіді різних типів по модулю або курсу загалом**, пост-обробка відкриває три макро-ефекти:

1. **360° Тріангуляція модуля (`Recognition × Execution × Articulation`):**
   - Тести перевіряють **впізнавання**, код — **застосування**, есе — **артикуляцію («чому це так працює»)**.
   - Учень, який набрав 90% у тесті й розв'язав типовий код, але не зміг пояснити принцип в есе, отримує точний маркер `FRAGILE` на рівні модуля, а не сліпу «п'ятірку».
2. **Крос-модульний «Ефект доміно» по графу знань (`Prerequisite Domino`):**
   - Аналізуючи готові вектори всіх модулів курсу вздовж ребер `Skill DAG`, алгоритм виявляє **первинний вузол-корінь (`Origin Gap`)**: наприклад, вузол у Модулі 1 із давнім статусом `FRAGILE` або `DISTORTED`, до якого сходяться помилки у Модулі 2 і Модулі 3.
   - Система замінює загальну пораду на точний діагноз: *«Повернення до 1 базової теми в Модулі 1 усуне причину труднощів у двох наступних розділах»*.
3. **Крива еволюції учня по курсу (`Learning Velocity & Shift`):**
   - Порівняння векторів *Модуль 1 $\rightarrow$ Модуль 2 $\rightarrow$ Модуль $K$* показує, чи зменшується розрив *Knowing vs Doing*, чи росте автономність (`GRADED/TRAINING`) і чи падає частка синтаксичних помилок (`SYNTAX`) — тобто вимірює **динаміку інтелектуального зростання учня в часі**.

### 5.4. Гібридний синтез через LLM (`Holistic Batch Mistake Analysis`)
- **На рівні сесії:** опціонально аналізує лише перелік неправильних відповідей однієї сесії для формулювання спільного `Root Cause`.
- **На рівні всього курсу:** LLM **ніколи** не отримує 500 сирих відповідей — модель отримує лише стислі **вектори модулів + знайдений DAG-ланцюг доміно + топ-3 кластери оман** і формує цілісний підсумок розвитку учня по курсу (з обов'язковим детермінованим fallback при відсутності API-ключа).

---

## 🛡️ 6. Захист достовірності & Етика відображення

### 6.1. Поріг статистичної достатності (`Sample Size Confidence Guard`)
| Обсяг даних у відповідному масштабі (`scope`) | Рівень впевненості | Правило виводу |
| :--- | :---: | :--- |
| **$N < 5$ спроб** (або $< 2$ завдань на вісь) | `INSUFFICIENT_DATA` | Лише факти по окремих відповідях. **Заборонено** робити узагальнення про стиль мислення чи втому. |
| **$5 \le N < 10$ спроб** або 1 модальність | `PRELIMINARY_SIGNAL` | Попередні спостереження з приміткою *«Профіль уточнюється в міру накопичення відповідей»*. |
| **$N \ge 10$ спроб** і $\ge 2$ модальності | `CONFIDENT_PROFILE` | Повноцінний Профіль мислення, карта Ментальної моделі та (на рівні курсу) траєкторія еволюції. |

### 6.2. Різні проєкції для учня та викладача
- **Для учня (`apps/student`):** лише конструктивні, доброзичливі орієнтири — сильні сторони (`CONSOLIDATED`), делікатне пояснення виявленої омани, точні посилання на розділи `apps/study` та практична порада щодо темпу роботи. Жодних сирих скорів довіри $C_{\text{trust}}$ або стигматизуючих ярликів.
- **Для викладача (`apps/teacher`):** повна професійна панель: 6 осей Профілю мислення, індикатор покритих модальностей (`ModalityCoverage`), карта вузлів Ментальної моделі, `Origin Gap` ланцюга доміно по курсу, тренд еволюції між модулями та синтезований `Root Cause`.

---

## 📐 7. Оновлена структура контрактів (`@sbc/types`)

```ts
export type DiagnosisScope = 'SESSION' | 'MODULE' | 'COURSE';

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
  supports360Triangulation: boolean; // true коли присутні всі 3 типи
}

export interface StudentThinkingProfileDto {
  confidence: ProfileConfidenceLevel;
  sampleSize: number;
  coverage: ModalityCoverageDto;
  declarativeMastery: number | null; // null якщо немає CHOICE/ESSAY
  proceduralMastery: number | null;  // null якщо немає CODE
  consistencyIndex: number;          // K_cons [0..1]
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

export interface StudentMentalModelReportDto {
  studentId: string;
  courseId: string;
  scope: DiagnosisScope;
  scopeTargetId?: string; // sessionId або moduleId
  generatedAt: string;
  thinkingProfile: StudentThinkingProfileDto;
  mentalModelNodes: MentalModelNodeDto[];
  dominoChains?: PrerequisiteDominoChainDto[];     // Для scope = 'COURSE'
  evolutionTrajectory?: CourseEvolutionTrajectoryDto; // Для scope = 'COURSE'
  rootCauseSummary: string;
  nextStudyLinks: Array<{ title: string; url: string }>;
}
```
