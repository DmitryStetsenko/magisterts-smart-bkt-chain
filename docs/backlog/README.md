# 📌 Реєстр Ідей та Майбутніх Доопрацювань (Product Backlog)

Цей документ акумулює концептуальні ідеї, архітектурні покращення та інструменти валідації, які планується реалізувати в системі **Smart-BKT-Chain**.


---

## 🗂️ Стислий Реєстр Завдань Беклогу (Quick Register)

| ID | Jira Key | Пріоритет | Статус | Цільовий компонент / модуль | Короткий опис задачі |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`[BACKLOG-13]`** | `SBC-441..459` | 🟠 **P2 (High)** | `DONE` *(Етап 1 + Етап 2 DONE)* | `apps/api`, `packages/types`, `packages/ui`, `apps/teacher`, `apps/student`, `apps/admin` | **4-рівнева пост-обробка і візуалізація (`Сесія -> Модуль -> Курс -> Міжкурсовий портрет`): Етап 1 (`SBC-447..451`) та Етап 2 (`CROSS_COURSE` з Time Decay, `CohortItemAnalyzer` з D-індексом, NLG fallback і UI у 3 порталах — `SBC-455..459`) повністю реалізовані й перевірені E2E** |
| **`[BACKLOG-12]`** | `SBC-439` | 🟠 **P2 (High)** | `PARTIAL_DONE` *(ядро CDM + Когортний аудит у `[BACKLOG-13]`)* | `apps/api`, `packages/types`, `packages/ui`, `apps/*` | **Асинхронний контур Когнітивної Діагностики Пост-Фактум (CDM/MMLA): Матриця «Знаю vs Вмію», Профіль Блума, Root Cause, Профіль втоми, NLG-резюме та Когортний аудит контенту вже реалізовані в `domain/diagnosis`; у резерві — `Post-Submit Micro-Probes` для `Test-Out` (див. `docs/brainstorm/24`)** |
| **`[BACKLOG-11]`** | `SBC-434` | ⚪ **P1 (Critical)** | `DONE` | `packages/ui`, `apps/study`, `apps/student`, `apps/teacher`, `apps/admin` | **Повний аудит і адаптація контрастності Світлої Теми (WCAG AA/AAA): усунення нечитабельних `text-white`, світлих акцентів `text-*-200/300/400/500`, темних `bg-*-950/*` та перемикання Monaco** |
| **`[BACKLOG-10]`** | `SBC-315` | ⚪ **P1 (Critical)** | `DONE` | `packages/ui`, `apps/*` | **Канонічний `M-FSD` Shared UI-Kit (`Button`, `Modal`, `ConfirmModal`, `Badge`, `Tooltip`, `DropdownSelect`) у `@sbc/ui`, міграція всіх порталів та повна декомпозиція view-монолітів у `views/` і `widgets/`** |
| **`[BACKLOG-9]`** | `SBC-311` | 🟠 **P2 (High)** | `ACCEPTED` | `apps/student` | **Режим експрес-підтвердження знань екстерном (Test-Out Fast-Track) у тренажері без проходження всієї теорії** |
| **`[BACKLOG-7]`** | `SBC-347` | ⚪ **P2 (High)** | `DONE` | `apps/student`, `domain/learning` | Інтерактивний дидактичний шар навчання: inline-капсула теорії ($P(L_n) < 0.35$) та Misconception Engine для квізів/коду (`SBC-271`, `SBC-281`, `SBC-287`, `SBC-347`) |
| **`[BACKLOG-1]`** | `SBC-313` | 🟡 **P2 (High)** | `PROPOSED` | `apps/admin` | Інструмент аудиту та валідації курсів на відповідність педагогічним стандартам (Linter & Validator) |
| **`[BACKLOG-4]`** | `SBC-314` | ⚪ **P3 (Medium)** | `DONE` | `apps/student`, `apps/teacher` | Ергономіка та безпечний протокол перемикання навчальних курсів (`SBC-272`, `SBC-273`, `SBC-274`, `SBC-438`) |
| **`[BACKLOG-8]`** | `SBC-312` | ⚪ **P1 (Critical)** | `DONE` | `apps/study`, `apps/student` | Семантична вкладена маршрутизація Next.js App Router, повна SEO-оптимізація та протокол Deep Linking |
| **`[BACKLOG-6]`** | `SBC-346` | ⚪ **P2 (High)** | `DONE` | `packages/types`, `apps/*` | Наповнення спільного пакета `@sbc/types` наскрізними DTO контрактами та повна інтеграція в усі застосунки (`SBC-280`, `SBC-284`, `SBC-346`) |
| **`[BACKLOG-2]`** | `SBC-278` | ⚪ **P2 (High)** | `DONE` | `apps/api` (`TaskSequencer`) | Запобіжники модальності у алгоритмі вибору завдань (Fallback Modality Guard) |
| **`[BACKLOG-3]`** | `SBC-271` | ⚪ **P3 (Medium)** | `DONE` | `apps/student` (UI) | Чесна візуалізація адаптивних дій та приглушений стан відсутнього авторського контенту |
| **`[BACKLOG-5]`** | `SBC-276` | ⚪ **P1 (Critical)** | `DONE` | `apps/api`, `apps/teacher` | Курс-ізольоване скидання прогресу студента (Course-Scoped Student BKT Reset) замість глобального |

---

## 🛠️ 1. Валідація курсів та захист педагогічних механік (Pedagogical QA)

### 🧩 [BACKLOG-1] Інструмент аудиту та валідації курсів на відповідність педагогічним стандартам у кабінеті Адміністратора (`apps/admin`)

- **Проблема:**
  Якщо методист, викладач або розробник створює курс вручну чи завантажує новий банк завдань без суворого дотримання авторської специфікації (`03_task_authoring_and_pedagogical_specification.md`), можуть виникати критичні педагогічні аномалії. Наприклад:
  - Учень помиляється на базовому концептуальному квізі, а система як «допоміжне» видає складне практичне завдання з кодом, оскільки в базі не вистачає ізоморфного бліцу на цей `subConcept`.
  - Порушується баланс когнітивної тріади (EASY / MEDIUM / HARD).
  - Відсутні ізоморфні завдання для ремедіації, підказки Сократа або тест-кейси.

- **Запропоноване рішення (Admin Course Quality Linter / Validator):**
  Розробити в кабінеті Адміністратора ([`apps/admin`](file:///apps/admin)) інтерактивний інструмент/застосунок **«Course Integrity & Pedagogy Linter»**, який автоматично сканує обраний курс і перевіряє його за чеклистом:
  1. **Rule: Subconcept Triad & Blitzes (Повнота когнітивної тріади):**
     - Кожен `subConcept` повинен мати як мінімум одне завдання базового рівня (квіз) та обов'язковий ізоморфний бліц для ремедіації на випадок помилки.
  2. **Rule: Modality Consistency (Сумісність типів завдань):**
     - Перевірка, що в межах одного `subConcept` теоретичні питання не змішуються з несумісними розрахунковими чи інженерними задачами.
  3. **Rule: Remediation Readiness (Готовність до спрощення):**
     - Для кожного завдання високої/середньої складності має бути визначено простіший крок деградації (Graceful Degradation).
  4. **Rule: Socratic Hints Integrity:**
     - Перевірка наявності дворівневих підказок з прогресивними штрафами (15% / 30%) для практичних завдань.
  5. **Візуальний звіт та бейджі:**
     - Підсвічування «вузьких місць» у курсі: червоні бейджі (Critical Violation — відсутній ізоморфний бліц), жовті (Warning — відсутній HARD рівень), зелені (100% Pedagogy Compliant).
     - Блокування активації або публікації курсу для студентів, доки критичні зауваження не виправлено.

---

## 🛡️ 2. Системний захист на рівні рушія завдань (`TaskSequencer` Guardrails)

### 🧩 [BACKLOG-2] Запобіжники модальності у алгоритмі вибору завдань (Fallback Modality Guard) — ВПРОВАДЖЕНО (SBC-278)

- **Проблема:**
  Якщо в базі виявився курс з неповною когнітивною тріадою або відсутністю ізоморфного бліцу, стандартний Fallback секвенсора не повинен хаотично змінювати тип діяльності (наприклад, перемикати учня з теоретичного квізу на написання складного коду).
- **Впроваджене рішення:**
  1. **Сувора валідація модальності (`TaskSequencer`):**
     - Впроваджено предикати `matchesModalityStrict`, які класифікують завдання за модальностями (`SINGLE_CHOICE` / `MULTIPLE_CHOICE` vs `CODE` vs `TEXT_ESSAY` / `OPEN_TEXT`).
     - При ремедіації (`preferredDifficulty === 'EASY'`) або виборі наступного завдання секвенсор фільтрує кандидатів відповідно до активної модальності.
     - Якщо учень помилився на квізі, секвенсор **в жодному разі не повертає завдання з кодом** (`taskType: 'CODE'`). При відсутності ізоморфного бліцу повертається `null`, що спонукає систему активувати теоретичну ремедіацію та вивчення матеріалу.
  2. **Захист на рівні API контролера (`task.controller.ts`):**
     - Фолбек вибору першого завдання курсу при деградації також враховує активну модальність і не допускає випадкового стрибка на код при помилці в тестових питаннях.
  3. **Unit-тестування (`task-sequencer.spec.ts`):**
     - Створено тести на перевірку повернення `null` при відсутності ізоморфних квізів та успішного підбору ізоморфного бліцу без стрибка у код.

---

## 🎨 3. Інтерфейсні стандарти та наочність адаптації (UI Transparency)

### 🧩 [BACKLOG-3] Чесна візуалізація адаптивних дій (Honest Inactive State for Missing Content) — ВПРОВАДЖЕНО (SBC-271)

- **Принцип:**
  Якщо певна функція (підказки Сократа, посилання на конспект теорії, допоміжний ізоморфний бліц) передбачена архітектурою платформи, але автор конкретного курсу чи завдання не заповнив відповідні дані, елементи керування **не повинні приховуватися з екрана**.
- **Поведінка інтерфейсу:**
  - Кнопки залишаються на своїх постійних місцях, але переходять у приглушений стан `disabled` із пояснювальними бейджами (наприклад: *«Підказки не закладені автором»*, *«Теорія (—)»*, *«Допоміжний бліц відсутній»*).
  - Це демонструє користувачеві та викладачеві повноту механіки платформи і відразу виявляє прогалини в контенті курсу.

---

## 🧭 4. Користувацький досвід перемикання курсів та тестові сценарії (Course Switching UX)

### 🧩 [BACKLOG-4] Ергономіка та протокол перемикання навчальних курсів у режимі тестування й демонстрації — ВПРОВАДЖЕНО (SBC-272, SBC-273, SBC-274, SBC-438)

- **Статус:** DONE (`SBC-272`, `SBC-273`, `SBC-274`, `SBC-438`; `SBC-314` закрито).
- **Проблема:**
  У процесі демонстрації, захисту магістерської роботи чи тестування кількох курсів одночасно (`js-dev`, `web-algorithms-school`, `english-b2`, `ukraine-law`) перемикання курсу без збереження контексту та підтвердження призводило до скидання вибраної дисципліни після `F5` або випадкової втрати прогресу поточного завдання.
- **Впроваджене рішення:**
  1. **Персистентність активного курсу (`SBC-272`, `SBC-438`):** збереження вибраного курсу в `localStorage` (`sbc_student_active_course`, `sbc_teacher_active_course`) та синхронізація URL `/practice/${slug}` у `apps/student`.
  2. **Інформаційне сповіщення (`SBC-273`):** плаваючий toast-банер при зміні активної дисципліни в `apps/student` та `apps/teacher`.
  3. **Модальне підтвердження переходу (`SBC-274`):** діалог `pendingCourseSlug` із попередженням про скидання незбереженого коду та завантаження нової траєкторії BKT.
  4. **Примітка:** додаткові ідеї (dirty-перевірка, плаваючий демо-світчер, транзитний екран та `BroadcastChannel`) закрито як непотрібні.

---

## 🎯 5. Точкове керування прогресом та життєвим циклом студента (Student Lifecycle & State Scoping)

### 🧩 [BACKLOG-5] Курс-ізольоване скидання прогресу студента (Course-Scoped Student BKT Reset) — ВПРОВАДЖЕНО (SBC-276)

- **Проблема:**
  Раніше ендпоінт бекенду `POST /api/v1/bkt/reset/:studentId` виконував виключно глобальне очищення бази, скидаючи одночасно прогрес студента по всіх дисциплінах.
- **Впроваджене рішення:**
  1. **Параметризація бекенду (`apps/api`):**
     - Додано параметр `?courseSlug=...` до ендпоінту `POST /api/v1/bkt/reset/:studentId?courseSlug=...`.
     - При наявності параметра очищаються виключно вузли навичок, завдання та сесії телеметрії, які належать дисципліні `course.slug`.
  2. **Дворівневе модальне вікно в UI Викладача (`apps/teacher`):**
     - Основна безпечна кнопка: **«🎯 Скинути тільки курс "[Назва]"»** (виконується відразу).
     - Небезпечна червона зона: **«⚠️ Повне анулювання акаунта (всі курси)»**, захищена обов'язковим чекбоксом-тоглером: *«Я розумію ризики і підтверджую глобальне скидання»*. Кнопка стає активною лише після увімкнення тоглера.

---

## 🏗️ 6. Наскрізні контракти монорепозиторію та дидактичний шар адаптивного навчання (Adaptive Learning Layer)

### 🧩 [BACKLOG-6] Наповнення спільного пакета `@sbc/types` наскрізними DTO контрактами для всіх застосунків — ВПРОВАДЖЕНО (SBC-280, SBC-284, SBC-346)

- **Проблема:**
  Початково пакет `packages/types` містив лише базовий каркас, через що застосунки (`apps/api`, `apps/student`, `apps/teacher`, `apps/admin`) дублювали локальні TypeScript-інтерфейси завдань, результатів оцінювання, BKT-стану, сокетів телеметрії або використовували `any`.
- **Впроваджене рішення (`SBC-280`, `SBC-284`, `SBC-346`):**
  1. Реалізовано модульну структуру доменних контрактів у `packages/types/src/`:
     - `tasks.types.ts`: `TaskDto`, `TaskType`, `QuizOptionDto`, `TestCaseDto`, `SocraticHintDto`, `MisconceptionDto`, `SubmitTaskPayloadDto`, `CodeTestDetailDto`, `SemanticJudgeRubricsDto`, `SemanticEvaluationOutputDto`, `TaskEvaluationResponseDto`, `ReviewQueueItemDto`.
     - `bkt.types.ts`: `BktParametersDto`, `BktEngineParametersDto`, `BktEngineStateResultDto`, `BehavioralSignalsDto`, `AdjustedSlipGuessDto`, `BktEvaluationUpdateDto`, `StudentAdjustmentDto`, `StudentAnalyticsItemDto`.
     - `sequencing.types.ts`: `SkillNodeDomainDto`, `TaskDomainDto`, `TaskSequencerResultDto`, `RecommendedTaskResponseDto`, `SkillNodeDto`, `CourseDto`.
     - `telemetry.types.ts`: `TelemetryEventDto`, `BehavioralMetricsDto`, `TelemetryMetricsDto`, `TelemetrySocketPayloadDto`, `StudentSubmissionWsNotificationDto`.
     - `learning.types.ts`: `TheoryCapsuleDto`, `ScaffoldingStateDto`, `AdaptiveFeedbackDto`, `LessonUnitDto`, `CourseCurriculumDto`.
  2. Налаштовано комбінований пайплайн компіляції `packages/types` (`dist/index.js` + `dist/index.d.ts`, автоматичний `postinstall` та `transpilePackages` у `next.config.ts` усіх клієнтських порталів).
  3. Повністю уніфіковано контракти у `apps/api` (контролери, `BktEngine`, `BehavioralAdjuster`, `TaskSequencer`, `OpenAnswerEvaluatorService`, `TelemetryGateway`), `apps/admin` (`SkillDagEditor`, `CourseManager`), `apps/student`, `apps/teacher` та `apps/study` з ліквідацією локальних дублів та `any`-станів.

---

### 🧩 [BACKLOG-7] Інтерактивний дидактичний шар навчання (Just-in-Time Theory & Misconception-Driven Scaffolding) — ВПРОВАДЖЕНО (SBC-347)

- **Статус:** DONE (`SBC-347`)
- **Контекст та проблема:**
  Згідно з аналізом магістерської роботи, адаптивне навчання (Intelligent Tutoring System) вимагає не лише перевірки відповідей, а й надання навчального контенту та персоналізованої когнітивної діагностики саме в момент виявлення утруднення (Just-in-Time Learning).
- **Впроваджене рішення (`SBC-347`):**
  1. **Мікро-модуль Just-in-Time Theory (`apps/student`):**
     - Реалізовано безрамкову висувну шторку `JustInTimeTheoryDrawer` на базі `<DrawerSection>` (`@sbc/ui`), яка відкриває структуровану теоретичну капсулу (`TheoryCapsuleDto` з `@sbc/types`: ключова ідея, приклади коду, чек-лист самоперевірки) прямо в тренажері без перемикання вкладки та без втрати коду в редакторі, із додатковим посиланням на повний Zen-урок у `apps/study` (`resolveStudyUrl`).
     - Додано автоматичну пропозицію експрес-теорії у блоці зворотного зв'язку при падінні $P(L_n) < 0.35$ або виявленні когнітивної омани (`offerJustInTimeTheory`).
  2. **Діагностика типових помилок (`MisconceptionMatcher` у `apps/api`):**
     - Створено чистий доменний сервіс `apps/api/src/domain/evaluation/misconception-matcher.ts`, який зіставляє хибні відповіді на квізи (`SINGLE_CHOICE` / `MULTIPLE_CHOICE` за `triggerOptionId` та `missing:<id>`), невдалі рішення `CODE` (за регулярним виразом `triggerPattern` по коду або виводу помилок часу виконання) та відкриті есе (`TEXT_ESSAY`).
     - Наповнено банки завдань (`js-tasks.data.ts`, `school-web-tasks.data.ts`, `seed.ts`) структурованими оманами `MisconceptionDto[]` та реалізовано персоналізоване когнітивне роз'яснення в `StudentPortalApp.tsx` замість сухого «Невірно».
  3. **Сократівський діалог із калібруванням приросту $P(L_t)$ (Scaffolding):**
     - Покрокове розгортання підказок (`socraticHints`) синхронізовано з бекенд-оцінюванням `POST /api/v1/bkt/evaluate`: при використанні підказок (`revealedHintLevel`, `appliedPenaltyPct`) позитивний приріст апостеріорної ймовірності $\Delta P(L_t)$ пропорційно демпфується на величину штрафу.


---

## 🌐 7. Архітектура семантичного роутингу, SEO та міжпортальних переходів

### 🧩 [BACKLOG-8] (SBC-312) Семантична вкладена маршрутизація Next.js App Router, повна SEO-оптимізація та протокол Deep Linking — ВПРОВАДЖЕНО (SBC-312)
- **Пріоритет:** ⚪ **Пріоритет №1 (Critical)**
- **Статус:** DONE
- **Документ брейншторму:** [docs/brainstorm/12_seo_routing_architecture.md](file:///docs/brainstorm/12_seo_routing_architecture.md)
- **Цільові застосунки:** apps/study (порт 3006), apps/student (порт 3002).
- **Контекст та інженерна проблема:**
  Поточна реалізація підручника apps/study та тренажера apps/student побудована за шаблоном Single-Page App (односторінковий page.tsx), де перемикання курсів, модулів і завдань зберігається лише в React useState().
  Це спричиняє критичні недоліки:
  1. *Повна відсутність індексації уроків Google/пошуковиками (Zero SEO).*
  2. *Неможливість поділитися прямим посиланням або додати урок у закладки.*
  3. *Втрата стану при перезавантаженні сторінки або натисканні стрілок браузера «Назад/Вперед».*
  4. *Неможливість прямого переходу (Deep Linking) з уроку підручника до відповідної навички в тренажері без ручного пошуку.*
- **Заплановані етапи реалізації:**
  1. **Файлова маршрутизація apps/study:**
     - Створення вкладеної структури src/app/courses/[courseSlug]/[moduleSlug]/[unitSlug]/page.tsx.
     - Автоматичний редирект з кореня / на перший доступний урок першого курсу.
     - Реалізація generateStaticParams() для SSG-компіляції всіх відомих тем підручника.
     - Впровадження динамічних метаданих generateMetadata (title, description, canonical link, OpenGraph).
     - Додавання мікророзмітки Schema.org (LearningResource, BreadcrumbList).
  2. **Файлова маршрутизація apps/student:**
     - Створення вкладеної структури src/app/practice/[courseSlug]/[skillSlug]/page.tsx.
     - Зчитування параметрів маршруту при вході, вибір активного курсу та фільтрація черги завдань BKT за вказаною навичкою skillSlug.
     - Підтримка зворотної навігації «← Повернутися до підручника» за параметром ?source=study&unit=....

---

## ⚡ 8. Експрес-діагностика та вільна траєкторія (Adaptive Fast-Track)

### 🧩 [BACKLOG-9] (SBC-311) Режим експрес-підтвердження знань екстерном (Test-Out Fast-Track) у тренажері apps/student
- **Пріоритет:** 🟠 **Пріоритет №2 (High)**
- **Статус:** ACCEPTED
- **Документ брейншторму:** [docs/brainstorm/11_adaptive_learning_path_strategy.md](file:///docs/brainstorm/11_adaptive_learning_path_strategy.md)
- **Цільовий застосунок:** apps/student (порт 3002).
- **Контекст та дидактична проблема:**
  Користувачі з попереднім досвідом у програмуванні не повинні бути змушені послідовно читати базову теорію та виконувати прості завдання крок за кроком. Потрібен механізм «екстернату», який дозволяє миттєво підтвердити володіння темою через інтенсивний челендж.
  *Важливе архітектурне розмежування:* підручник apps/study залишається спокійним Zen-простором читання без оцінювального стресу; будь-яке тестування та калібрування BKT здійснюється виключно в apps/student.
- **Заплановані етапи реалізації:**
  1. Кнопка **«⚡ Скласти екстерном (Test-Out)»** у кабінеті студента для будь-якої закритої навички.
  2. Генерація компактного міні-челенджу: 3 запитання/задачі підвищеної складності (HARD).
  3. При успішному проходженні ($\ge 85\%$): пряме оновлення P(L_n) = 0.95$ у БД Prisma, відкриття навички в графі та автоматичне розблокування наступних розділів у підручнику apps/study.

---

## 🎨 9. Архітектура компонентної бази та дизайн-система (FSD Shared UI-Kit)

### 🧩 [BACKLOG-10] (SBC-315) Побудова канонічного FSD Shared UI-Kit (Button, Modal, Badge, Tooltip, Select) у @sbc/ui
- **Пріоритет:** 🔴 **Пріоритет №1 (Critical — після завершення роутингу SBC-312)**
- **Статус:** DONE (реалізовано у рамках стандарту `M-FSD` — Фази 1–3, гілка `feat/monorepo-fsd-ui-kit`)
- **Цільові пакети та застосунки:** packages/ui (@sbc/ui), pps/student, pps/study, pps/teacher, pps/admin.
- **Контекст та інженерний дефіцит:**
  Поточна кодова база веб-застосунків дублює атомарні UI-елементи (кнопки дій, діалоги підтвердження дій, кольорові бейджі BKT та складності, інпути) за допомогою inline Tailwind CSS безпосередньо в кожному екрані. Це призводить до:
  1. *Візуальної неузгодженості:* різні застосунки мають відмінні радіуси, тіні та відступи для однакових кнопок чи модалок.
  2. *Порушення Правила 6 монорепозиторію (DRY & Reusability First):* сотні рядків коду копіюються для модальних діалогів підтвердження дій (reset state, перемикання курсів).
  3. *Відсутності канонічного шару shared/ui за стандартом Feature-Sliced Design (FSD):* фічі застосунків змушені верстати примітиви самостійно.
- **Запланована структура packages/ui/src/shared/ui/:**
  - utton/Button.tsx: поліморфна типізована кнопка з варіантами primary, secondary, ccent, outline, ghost, станами завантаження isLoading та іконками.
  - modal/Modal.tsx та modal/ConfirmModal.tsx: доступне модальне вікно (портал, бекдроп з розмиттям, плавна анімація, закриття за Esc).
  - adge/Badge.tsx: уніфіковані бейджі (kt-mastery, difficulty-level, status-pill).
  - 	ooltip/Tooltip.tsx: інтерактивні спливаючі підказки для метрик та описів.
  - select/DropdownSelect.tsx: доступний стилізований селектор курсів та студентів.
- **Поетапний план реалізації:**
  1. Розробка слайсу packages/ui/src/shared/ui за FSD з 100% типізацією TypeScript.
  2. Публікація та оновлення публічного API @sbc/ui.
  3. Поетапний рефакторинг застосунків із заміною ручних модалок та кнопок на імпорти з @sbc/ui.

---

## 🧠 10. Когнітивна Діагностика Пост-Фактум (CDM) та Когортна Валідація Контенту

### 🧩 [BACKLOG-12] (SBC-439) Неблокуючий CDM/MMLA Пост-Процесинг, «Цифровий Паспорт Компетентностей» та Когортний Аудит
- **Пріоритет:** 🟠 **Пріоритет №2 (High)**
- **Статус:** `PARTIAL_DONE` *(Матриця Знаю/Вмію, Профіль Блума, Root Cause кластери, Профіль втоми, NLG-резюме та Когортний аудит реалізовані через `[BACKLOG-13]` `SBC-447..459`; у резерві — `Post-Submit Micro-Probes` для `Test-Out`)* — концепція [`CONCEPT-04`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/concepts/04_cognitive_diagnosis_and_competency_passport.md) та детальний брейншторм [`docs/brainstorm/24`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/24_cognitive_diagnosis_post_processing_and_competency_passport.md)
- **Цільові пакети та застосунки:** `packages/types`, `packages/ui`, `apps/api` (`domain/diagnosis`, `BullMQ`), `apps/student`, `apps/teacher`, `apps/admin`, `apps/study`.
- **Ключовий задум:**
  Доповнити синхронне ядро `BehavioralAdjuster -> BktEngine -> TaskSequencer` асинхронним шаром когнітивної діагностики пост-фактум (`Cognitive Diagnosis Modeling`):
  1. **Матриця «Знаю vs Вмію» ($P_{\text{decl}}$ vs $P_{\text{proc}}$) та Профіль Блума:** розділення декларативної і процедурної майстерності + оцінка когнітивної глибини (`Remember/Understand`, `Apply`, `Analyze/Evaluate`).
  2. **Root Cause Misconception Graph:** крос-задачна агрегація `detectedMisconception` і `subConcept` із прямими deep links у параграфи `apps/study`.
  3. **3-шаровий «Цифровий паспорт компетентностей»:** кількісні показники + детермінований/NLG-висновок + 2–3 точні кроки ремедіації («діагноз для викладача за 15 секунд»).
  4. **Профіль втоми (`FatigueProfiler`) та Когортний аудит контенту:** відстеження динаміки $P(S)$ у межах сесії, «Детектор параграфів підручника» та індекс дискримінації $D$ завдань у синергії з `SBC-313` (`[BACKLOG-1]`).
  5. **Верифікація авторства без стилометрії:** аналіз послідовності прогонів коду (`Code Execution Diff Evolution`) та точкові 10-сек `Post-Submit Micro-Probes` виключно для `Test-Out` (`SBC-311`) або аномалій у `GRADED`.

### 🧩 [BACKLOG-13] (SBC-441..459) 4-рівнева пост-обробка відповідей і візуалізація: «Профіль мислення» та «Ментальна модель» (`CONCEPT-05`)
- **Пріоритет:** 🟠 **Пріоритет №2 (High)**
- **Статус:** `DONE` — **ЕТАП 1 (`SESSION → MODULE → COURSE` + Візуалізація 1 курсу, `SBC-447..451`) та ЕТАП 2 (`CROSS_COURSE` із Time Decay, `CohortItemAnalyzer` із D-індексом, `DiagnosisNlgService`, інтеграція в `apps/teacher`, `apps/student`, `apps/admin`, `SBC-455..459`) ПОВНІСТЮ РЕАЛІЗОВАНІ ТА ВЕРИФІКОВАНІ E2E** (специфікація [`05_thinking_profile_and_mental_model.md`](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/concepts/05_thinking_profile_and_mental_model.md))
- **Цільові пакети та застосунки:** `packages/types`, `packages/ui`, `apps/api` (`prisma`, `domain/diagnosis`, `BullMQ`), `apps/teacher`, `apps/student`, `apps/study`, `apps/admin`.
- **Ключовий задум:**
  Ієрархічна асинхронна реконструкція за пірамідою **`Сесія → Модуль → Курс → Міжкурсовий портрет`** (`Map-Reduce`), незалежна від окремого типу завдань (`ModalityCoverageDto` — працює на тестах only, коді only, есе only та повному міксі):
  1. **Етап 1 (`SESSION → MODULE → COURSE` + Візуалізація 1 курсу):** 6 осей Профілю мислення ($P_{\text{decl}}/P_{\text{proc}}$, $K_{\text{cons}}$, крива втоми/розкачки, стратегія корекції, автономність), 4 стани вузлів (`CONSOLIDATED`, `FRAGILE`, `DISTORTED`, `UNFORMED`), 360° тріангуляція, «Ефект доміно» (`Origin Gap`), таймлайн еволюції та 4-блокова візуальна карта студента (`@sbc/ui`, `apps/teacher`, `apps/student`).
  2. **Етап 2 (`CROSS_COURSE` — Надпредметний портрет):** об'єднання карт 2+ курсів (`CrossCourseCognitiveSignatureDto`) — відокремлення предмета від когнітивного почерку, `Meta-Learning Transfer`, мапа сильних модальностей та експоненційне старіння старих даних (`Time Decay`).
  3. **Захист достовірності:** шкала `Sample Size Confidence Guard` ($N < 5 \rightarrow \text{INSUFFICIENT\_DATA}$, $5 \le N < 10 \rightarrow \text{PRELIMINARY\_SIGNAL}$, $N \ge 10 \rightarrow \text{CONFIDENT\_PROFILE}$).
- **Поетапний план реалізації (Roadmap по мікро-кроках):**
  - **ЕТАП 1 — Пост-обробка та візуалізація в межах ОДНОГО курсу (`SESSION → MODULE → COURSE`):**
    - *Фаза 1.1 (Контракти & БД):*
      1. Додати всі DTO (`DiagnosisScope`, `ModalityCoverageDto`, `StudentThinkingProfileDto`, `MentalModelNodeDto`, `PrerequisiteDominoChainDto`, `CourseEvolutionTrajectoryDto`, `CrossCourseCognitiveSignatureDto`, `StudentMentalModelReportDto`) у `packages/types` та перевірити `npm run build:types`.
      2. Додати модель `StudentDiagnosisSnapshot` (`studentId`, `courseId`, `scope`, `scopeTargetId`, `payloadJson`, `confidenceLevel`, `updatedAt`), розширити `BktHistory` полями контексту (`integrityMode`, `selectedOptionId`, `detectedMisconceptionTags`) та (за потреби) додати `TaskExecutionSnapshot` (`RUN_CODE` у Monaco) у канонічній схемі **`packages/database/prisma/schema.prisma`** + міграція БД.
    - *Фаза 1.2 (Чисте доменне ядро `apps/api/src/domain/diagnosis/` + Jest Unit Tests):*
      1. `thinking-profile.analyzer.ts`: розрахунок `ModalityCoverageDto`, 6 осей ($P_{\text{decl}}/P_{\text{proc}}$, $K_{\text{cons}}$, `STABLE_FOCUS`/`FATIGUE_DROP`/`WARM_UP_LAG`, `ITERATIVE_REFINEMENT`/`TRIAL_AND_ERROR`, дельта `TRAINING/GRADED`) та `Sample Size Confidence Guard`.
      2. `mental-model.analyzer.ts`: кластеризація дистракторів за `misconceptionTag`, класифікація збоїв (`SYNTAX` / `EDGE_CASE` / `CONCEPTUAL`), визначення стану вузлів (`CONSOLIDATED` / `FRAGILE` / `DISTORTED` / `UNFORMED`) та 360° тріангуляція.
      3. `course-macro.analyzer.ts`: побудова крос-модульного ланцюга доміно (`Origin Gap` по `Skill DAG`) та `CourseEvolutionTrajectoryDto` поверх готових векторів модулів.
      4. `diagnosis-report.builder.ts` + опціональний `diagnosis-nlg.service.ts`: формування `rootCauseSummary` (детерміновані шаблони + опціональний LLM batch-синтез із fallback) та підбір `nextStudyLinks` у `apps/study`.
      5. Набір Jest-тестів `apps/api/src/domain/diagnosis/*.spec.ts` (перевірка всіх 5 конфігурацій модальностей, порогів $N < 5 / 5\text{–}9 / \ge 10$, інверсій складності й ланцюгів доміно).
    - *Фаза 1.3 (Асинхронний BullMQ-пайплайн та REST API):*
      1. Зареєструвати фоновий воркер `diagnosis-post-process` у `BullMQ` (асинхронний тригер після `evaluate` / завершення сесії, без впливу на `< 50 ms` синхронного BKT).
      2. Реалізувати `DiagnosisController` із рольовим розмежуванням полів: `GET /diagnosis/students/me/courses/:courseId/mental-model` (конструктивна версія для `apps/student`) та `GET /diagnosis/students/:studentId/courses/:courseId/mental-model` (повна аналітика для `apps/teacher`).
    - *Фаза 1.4 (`M-FSD` UI-примітиви у `packages/ui/src/shared/ui/`):*
      1. Розробити безрамкові адаптивні до світлої/темної теми компоненти: `ThinkingProfileMatrix` (баланс *Knowing vs Doing* + 3-стовпчикова крива Старт/Середина/Фініш), `MentalModelDagMap` (кольорова карта станів вузлів + деталізація кластерів дистракторів), `DominoChainAlert` та `ModuleEvolutionChart`.
    - *Фаза 1.5 (Портали `apps/teacher` & `apps/student` + Playwright E2E):*
      1. `apps/teacher`: інтегрувати віджет `widgets/student-mental-model/` у `StudentAnalyticsWorkspace` (перемикач `SESSION | MODULE | COURSE`, 4-блокова карта студента, індикатори впевненості й покриття модальностей).
      2. `apps/student`: інтегрувати делікатну карту «Мій профіль розуміння курсу» у профілі / огляді прогресу з прямими deep links у `apps/study` (без балів підозрілості чи стигматизуючих ярликів).
      3. Створити Playwright E2E тест (`tests/e2e/`), що перевіряє цикл: проходження змішаних завдань $\rightarrow$ фонова генерація звіту $\rightarrow$ візуалізація 4 блоків у `apps/teacher` та перехід за `nextStudyLinks` у `apps/study` з кабінету студента.
  - **ЕТАП 2 — Міжкурсовий портрет студента (`CROSS_COURSE`) та Когортний аудит контенту (`CONCEPT-04`):**
    - *Фаза 2.1 (Агрегатор `CROSS_COURSE` з `Time Decay`):*
      1. `cross-course-signature.analyzer.ts`: агрегація збережених звітів курсів (`scope = 'COURSE'`) із ваговим коефіцієнтом свіжості $w_c = \exp(-\lambda \cdot \Delta t)$ (`Domain-Independent Cognitive Signature`, `Meta-Learning Transfer`, `Cognitive Affinity Profile`).
      2. Ендпоінти `GET /diagnosis/students/me/portfolio` та `GET /diagnosis/students/:studentId/portfolio`.
    - *Фаза 2.2 (UI Міжкурсового портрета & Синергія з `SBC-313`):*
      1. Секція міжкурсового портрета студента в `apps/teacher` та `apps/student` (активується при $\ge 2$ курсах).
      2. Інтеграція `CohortItemAnalyzer` («Детектор параграфів підручника» + індекс дискримінації $D$) із лінтером курсів `SBC-313` (`[BACKLOG-1]`) у `apps/admin` + E2E-тестування.
- **Технічні інваріанти та запобіжники впровадження (`Zero-Regression Guardrails`, `SBC-445`):**
  1. *Контекст спроби у `BktHistory`:* у `packages/database/prisma/schema.prisma` обов'язково додати поля `integrityMode PracticeIntegrityMode @default(TRAINING)`, `selectedOptionId String?` та `detectedMisconceptionTags String[] @default([])` (щоб не втрачати старі записи і коректно рахувати дистрактори та дельту `TRAINING/GRADED`).
  2. *Фільтрація `ANNULLED` та скидань курсу (`SBC-276`):* агрегатор відкидає записи з `teacherReviewStatus = ANNULLED`, обмежує вибірку подіями після останнього `COURSE_BKT_RESET` у `StudentActivityLog` і тригерить перерахунок снепшота при анулюванні або скиданні.
  3. *BullMQ debounce & graceful fallback:* черга `diagnosis-post-process` використовує затримку `5–10 с` із дедуплікацією за `jobId = diagnosis:${studentId}:${courseId}` проти шторму запитів; якщо снепшота ще немає або Redis недоступний — спрацьовує детермінований fallback-розрахунок.
  4. *Плавна деградація без метаданих:* якщо у старих тестах не заповнені `misconceptionTag` чи `studyUnitUrl`, діагностика не падає й продовжує працювати по `topic`/`subConcept` і `difficulty`.
  5. *Контрастність та `M-FSD`:* усі діагностичні UI-компоненти в `packages/ui/src/shared/ui/` будуються виключно на `--sbc-*` токенах без рамок-матрьошок (`SBC-434` / `SBC-315`).
  6. *Політика скидання прогресу (`Progress Reset Semantics`):* при `reset-skill` додатково видаляти `TelemetrySession` цієї навички, а при будь-якому `reset` обов'язково очищувати/перераховувати `StudentDiagnosisSnapshot` (та ставити перерахунок `CROSS_COURSE` у BullMQ). Реалізувати два режими: `remediation` за замовчуванням (перед `deleteMany` записує компактний знімок `archiveBeforeReset` у `StudentActivityLog.payload`, без нової таблиці, для відстеження ефекту повернення в `apps/study` на таймлайні еволюції) та `?mode=hard` (стерильне очищення включно з архівом для демо та E2E).


