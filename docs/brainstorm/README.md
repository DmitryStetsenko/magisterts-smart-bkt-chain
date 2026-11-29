# 🧠 Brainstorm: База Ідей та Архітектурних Дискусій (Brainstorm Knowledge Hub)

Цей каталог призначений для фіксації результатів мозкових штурмів, концептуальних гіпотез, обговорення математичних моделей BKT, гейміфікації та архітектури комплексу **Smart-BKT-Chain**.

---

## 🗂️ Зміст сесій та тематичних досліджень

1. [01. Оцінювання Засвоєння Теми за Різними Типами Завдань та Телеметрією](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/01_evaluating_mastery_across_task_types.md)
   - *Дата:* 12 жовтня 2026
   - *Ключові теми:* Динамічні $P(G)$ та $P(S)$, когнітивний спектр типів задач (Single/Multi Choice, Code VM, Essay), коефіцієнт достовірності телеметрії ($\alpha$), триангуляція оцінки теми.

2. [02. Трансформація у Повноцінну EdTech-Екосистему](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/02_edtech_ecosystem_vision.md)
   - *Дата:* 13 жовтня 2026
   - *Ключові теми:* Just-in-Time теорія та інтервенції, Socratic AI-тьютор, RPG Skill Tree гейміфікація, Teacher Co-Pilot (пульс аудиторії), Proof-of-Competence без списування.

3. [03. Суто Технічна Архітектура EdTech-Платформи](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/03_technical_edtech_platform_architecture.md)
   - *Дата:* 13 жовтня 2026
   - *Ключові теми:* Реалізація у монорепозиторії, LearningSessionEngine (FSM), InterventionRouter, SocraticScaffoldingService, TelemetryIntegrityEngine (WPM/Burstiness), Prisma схема, Split-Screen Monaco, Live Classroom WebSocket.

4. [04. Семантична Перевірка Відкритих Текстових Відповідей та BKT](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/04_open_ended_questions_semantic_eval.md)
   - *Дата:* 14 жовтня 2026
   - *Ключові теми:* Багаторівневий пайплайн (Tier 1 Heuristics → Tier 2 Embeddings → Tier 3 LLM Judge), оцінка рубрик (Rubrics), інтеграція з телеметрією друку (paste events, WPM, hesitation), Soft-BKT зважування, Human-in-the-Loop в кабінеті викладача.

5. [05. Дедуплікація, Історія Версій та Еволюція Спроб у Черзі Перевірки Викладача](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/05_review_queue_deduplication_and_history.md)
   - *Дата:* 15 жовтня 2026
   - *Ключові теми:* Дедуплікація черги викладача, авто-заміщення спроб (superseding), таймлайн та семантичний Diff версій у ReviewQueueInspector, захист від спаму повторних відправок студентом.

6. [06. Рефакторинг та Спрощення Віджета Аномалій — Єдиний Конфігурований Віджет за Категоріями для Студента та Викладача](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/06_anomaly_tree_refactoring_categories_widget.md)
   - *Дата:* 19 жовтня 2026
   - *Ключові теми:* Ліквідація зайвих 4 підвкладок (DAG, Руни), відмова від 3-рівневих акордеонів, 4 чисті смислові категорії аномалій (Буфер обміну, Спідран, Семантичний спам, Когнітивне тертя), пропси та рольова конфігурація `AnomalyCategoriesWidget` для `student` та `teacher`.

7. [07. Порушення «Адаптивного Тупика» (Breaking the Adaptive Deadlock & Remediation Scaffolding)](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/07_breaking_adaptive_deadlock_and_scaffolding.md)
   - *Дата:* 22 жовтня 2026
   - *Ключові теми:* Подолання замкненого кола деградації завдань (The Frustration Loop), Scaffolding замість екзаменатора, мікро-теорія Just-in-Time, розбір типових помилок (Distractor Feedback), Human-in-the-Loop ескалація до викладача, тактичний відступ за графом передумов (DAG Backtracking), Cognitive Cool-Down та паркування завдань.

8. [08. Від Системи Оцінювання до Системи Адаптивного Навчання (Adaptive Learning Paradigm & Cross-App Contracts)](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/08_adaptive_learning_paradigm_and_cross_app_contracts.md)
   - *Дата:* 26 жовтня 2026
   - *Ключові теми:* Подолання пастки «розумного термометра» (Computerized Adaptive Testing vs Intelligent Tutoring System), відповідність букві й духу магістерського паспорта, збереження стабільного ядра та розширення монорепозиторію, повноцінне оживлення пакета `@sbc/types` (Shared Domain Contracts), еволюція навчального шару (картки теорії, Misconception Feedback, Parsons Problems) та Web3 Proof-of-Competence.

9. [09. Концепція Повного Гайду Платформи та Каталогу Застосунків (Master Guide & Ecosystem Apps Handbook)](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/09_complete_platform_handbook_and_guide_concept.md)
   - *Дата:* 28 жовтня 2026
   - *Ключові теми:* Єдиний наскрізний посібник платформи з 7 модулів, окремий вичерпний каталог усіх 5 застосунків екосистеми (`apps/study`, `apps/student`, `apps/teacher`, `apps/admin`, `apps/api`), рольові керівництва учня/вчителя/методиста, математичний апарат BKT та нижня асимптота, смартконтракти dNFT, FSD-архітектура та стандарти розробки.

10. [10. Архітектура та Науково-Практична Проекція Монорепозиторію в Специфікацію Магістерської Дисертації (`thesis_spec.json`)](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/10_thesis_spec_scientific_architecture.md)
    - *Дата:* 29 жовтня 2026
    - *Ключові теми:* Принцип єдиного джерела істини (Single Source of Truth), класифікація аналогів за 4 класами з виявленням сліпих зон (CTT, пастка термометра, спідран, copy-paste), математичний рушій BKT з регуляторами $P(S)$ та $P(G)$, нижня асимптота знань ($P_{\min}=0.05$), інтегральний індекс $C_{\text{trust}}$ та 4 класи аномалій, подолання адаптивного тупика (DAG Backtracking + Scaffolding), рольовий розподіл 5 застосунків екосистеми, зменшення RMSE з 0.382 до 0.214 та підтвердження через Soulbound dNFT.

11. [11. Стратегія Адаптивної Траєкторії: Шлюз Компетентності та Розмежування Ролей Підручника й Тренажера](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/11_adaptive_learning_path_strategy.md)
    - *Дата:* 1 листопада 2026
    - *Ключові теми:* Розмежування зон відповідальності: `apps/study` як бездистракційний Zen Focus підручник без тривожності оцінювання, `apps/student` як повноцінне середовище калібрування BKT та телеметрії; шлюз підтвердження компетенцій (Competency Verification Gateway) з порогом $P(L_n) \ge 0.85$ для розблокування наступних розділів; беклог режиму Test-Out (`SBC-311`).

12. [12. Архітектура Семантичної Маршрутизації та SEO для Next.js App Router](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/12_seo_routing_architecture.md)
    - *Дата:* 1 листопада 2026
    - *Ключові теми:* Впровадження вкладених семантичних URL замість односторінкового `useState` (`/courses/[courseSlug]/[moduleSlug]/[unitSlug]` та `/practice/[courseSlug]/[skillSlug]`); динамічні SEO метадані `generateMetadata`, статична генерація `generateStaticParams`, Schema.org JSON-LD; протокол міжпортальних глибоких посилань (Cross-App Deep Linking Protocol) між навчальними сервісами.


13. [13. Оптимізація та Декомпозиція Хедера Платформи (Header De-cluttering & Scope Architecture)](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/13_header_decluttering_and_scope_architecture.md)
    - *Дата:* 4 листопада 2026
    - *Ключові теми:* Усунення перевантаження та змішування контекстів (Scope Bleed), ліквідація дублювання назв курсів і модулів, розведення на Top App Header, Workspace Sub-Header та Drawer, інтерактивні мікро-поповери (Pills), перенесення профілю у правий сектор.

14. [14. Відповідність Проєкту Офіційно Затвердженій Темі Магістерської Роботи та Архітектура ШІ для Персоналізації](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/14_thesis_topic_alignment_and_ai_architecture.md)
    - *Дата:* 4 листопада 2026
    - *Ключові теми:* Семантичний мапінг офіційно затвердженої теми наказу («Розробка навчальної онлайн-платформи з використанням штучного інтелекту для персоналізації освітніх траєкторій»); наукове обґрунтування BKT (HMM / Dynamic Bayesian Networks) та динамічного секвенування (Automated Planning) як фундаментального ШІ (Explainable AI); архітектура мок-адаптерів для генеративних LLM (Gemini API); план реструктуризації акцентів дисертації.

15. [15. Дидактична Модель Експрес-Теорії та Протокол Прогресивної Ескалації Когнітивного Риштування](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/15_just_in_time_theory_and_progressive_scaffolding.md)
    - *Дата:* 7 листопада 2026
    - *Ключові теми:* Дилема Help Avoidance vs Help Arbitrage, розмежування «Підказка Сократа» (task-specific) vs «Експрес-теорія» (domain-level), протокол прогресивної ескалації риштування (розблокування теорії після Сократа 2+ або першої помилки), візуальний стан 🔒 з тултіпом, демпфування приросту майстерності в BKT, значення для спеціальностей 122 та 014.

16. [16. Наскрізна Архітектура Event Stream: Таксономія Подій, Педагогічні Інтервенції Викладача (Анулювання / Скидання) та Датасети для ШІ](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/16_student_and_teacher_event_telemetry_and_ai_dataset_architecture.md)
    - *Дата:* 9 листопада 2026
    - *Ключові теми:* Концепція наскрізності (Cross-App Omnipresence) між 5 застосунками, незмінний журнал подій (Append-Only Event Store), 5-рівнева таксономія подій, механіка анулювання результату викладачем (`TEACHER_SUBMISSION_ANNULLED`) та відкату BKT, супервізорний контур Human-in-the-Loop, автоматичний експорт JSONL/CSV датасетів для моделей Deep Knowledge Tracing (DKT / SAKT) та класифікаторів доброчесності.

17. [17. Архітектура, Виклики та План Запуску Комплексу Smart-BKT-Chain у Продакшен (Production Launch Readiness & Architecture)](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/17_production_launch_readiness_and_architecture.md)
    - *Дата:* 10 листопада 2026
    - *Ключові теми:* Мережева топологія та мульти-піддоменний шлюз Nginx, шкільна модель авторизації за кодом класу (Classroom Auth) без порушення захисту персональних даних неповнолітніх, ізольоване виконання коду (`isolated-vm` / Web Workers), персистенція DAG в `apps/admin`, Gasless Web3 SBT сертифікація майстерності (ERC-5192 на L2 Base/Sepolia), підключення Gemini 2.5 Flash до Tier 3 аналітичних есе, 4-етапна дорожня карта розгортання в хмарі.

18. [18. Повноцінна Авторизація через Google, Інвайт-Коди Класів, Гнучкий Енролмент Курсів та Адмін-Керування Користувачами](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/18_user_onboarding_google_auth_course_enrollment_and_admin_rbac.md)
    - *Дата:* 10 листопада 2026
    - *Ключові теми:* Google OAuth 2.0 та тумблер Test Mode Auth Bypass в адмінці, інвайт-коди класів (`/join/:code`) та індивідуальне призначення курсів учням, 3 дидактичні режими зарахування (`FULL_CYCLE`, `TESTING_ONLY`, `MODULAR`), вкладка `users` в `apps/admin` (таблиця користувачів, створення, редагування, блокування/видалення), розширення Prisma ORM (`Classroom`, `CourseEnrollment`, `SystemConfig`).

19. [19. Архітектура Налаштування Курсів, Модульна Дидактика, Пороги Майстерності BKT та Динамічний CMS](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/19_course_architecture_modular_curriculum_and_dynamic_cms.md)
    - *Дата:* 10 листопада 2026
    - *Ключові теми:* 3 рівні налаштування курсів (Admin CMS, Teacher Classroom Customization, Student/Study Portal), ієрархія Курс ➔ Модулі ➔ Skill DAG ➔ Завдання & Теорія, модель `CourseModule` у Prisma, пороговий BKT-гейтинг відкриття наступного модуля ($P(L_n) \ge 0.85$), селективне підключення модулів викладачем (`allowedModuleIds`), REST API CRUD для курсів і модулів.

20. [20. Продакшен-Архітектура Створення Курсів: Наскрізна Інтеграція, ШІ-Скеффолдинг, Табличний Імпорт/Експорт (Excel/Google Sheets) та Версіонування](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/20_production_course_creation_ai_scaffolding_and_tabular_integration.md)
    - *Дата:* 13 листопада 2026
    - *Ключові теми:* Наскрізний покроковий аудит курсу між 5 застосунками, аналіз вузьких місць ручного створення, ШІ-генератор повного каркасу курсу за 1 промптом (One-Shot Scaffolder) та контекстні копілоти на кожному кроці, 5-вкладочна книга SBC Workbook (Excel / Google Sheets) із двостороннім імпортом/експортом та попередньою валідацією, семантичне версіонування курсів (`v1.0.0` / `draft fork`), 100-бальний Pre-Flight Quality Linter, клонування/форкінг курсів викладачами та контентна телеметрія BKT.

21. [21. Наскрізна Система Тем (Світла/Темна), Нейтральна Сіра Палітра та Кастомізатор Теми](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/21_cross_app_theme_system_and_neutral_gray_palette.md)
    - *Дата:* 25 листопада 2026
    - *Ключові теми:* Дизайн-токени світлої та темної тем у `@sbc/ui`, усунення холодних синіх відтінків на користь нейтрального графіту/цинку, глобальна тема за замовчуванням у БД (`SystemConfig`), WCAG AA/AAA контрастність.

22. [22. Режими Проходження (Тренувальний vs Суворий «На Оцінку»), Серверне Блокування Підручника та Політики Викладача](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/22_practice_modes_study_lock_and_teacher_governance.md)
    - *Дата:* 26 листопада 2026
    - *Ключові теми:* Усунення асиметрії доступу до підручника в паралельній вкладці (`apps/study`), двоконтурна модель `IntegrityMode` (`TRAINING` vs `GRADED`) × `IntegrityPolicy` (`STUDENT_CHOICE` за замовчуванням vs `FORCED_GRADED` / `FORCED_TRAINING`), правило чистого старту без змішування прогресу (Zero-Mix Rule) на рівні навички/модуля, безпечне повторення вже оцінених навичок без втрати оцінки, крос-портальний `Study Lock Overlay` через WebSocket `/telemetry`, трекінг `visibilitychange` / `blur` та таймер контрольної для викладача.

23. [23. Архітектура `M-FSD` (Monorepo Feature-Sliced Design: Shared Foundation + Portal Slices) та Канонічний Shared UI-Kit (`SBC-315`)](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/23_monorepo_fsd_and_shared_ui_kit_architecture.md)
    - *Дата:* 27 листопада 2026
    - *Ключові теми:* Офіційне найменування підходу **`M-FSD`** (*Shared Foundation + Portal Slices*), повна матриця імпортів і залежностей, дерево прийняття рішень щодо розміщення коду, правила сегментів та Public API (`index.ts`), кількісні пороги декомпозиції монолітів (`app/page.tsx` ≤ 100 рядків), специфікація UI-Kit у `@sbc/ui/shared/ui/` на токенах `--sbc-*`, чеклист Pre-Commit аудиту та безпечний 3-фазний план міграції.

24. [24. Когнітивна Діагностика Пост-Фактум (CDM), «Цифровий Паспорт Компетентностей» та Когортний Аудит Контенту (`SBC-439`)](file:///d:/PROJECTS/MAGISTERS/SMART-BKT-CHAIN/docs/brainstorm/24_cognitive_diagnosis_post_processing_and_competency_passport.md)
    - *Дата:* 29 листопада 2026
    - *Ключові теми:* Неблокуючий асинхронний контур CDM/MMLA через BullMQ поверх синхронного BKT; матриця *Knowing vs. Doing* ($P_{\text{decl}}$ vs $P_{\text{proc}}$) і 4 квадранти профілю; розклад за глибиною таксономії Блума; крос-задачний Root Cause Analysis (`Misconception` кластери + глибокі посилання на `apps/study`); 3-шаровий «Цифровий паспорт компетентностей»; профіль когнітивної витривалості (`Fatigue Profiler`); когортний аудит підручника та індекс дискримінації завдань у зв'язці з `SBC-313`; `Code Execution Diff Evolution` та точкові `Post-Submit Micro-Probes` для `Test-Out` (`SBC-311`) з відмовою від хибно-позитивної стилометрії.


