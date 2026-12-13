# PORTFOLIO_PROMPT.md — Мастер-промпт под Claude Opus для `portfolio_38924.pdf` (Figma-Master V3)

Все проверенные данные команды **Pulsar FTC #38924**, 11 участников, история `Bitly9`, расчётная масса `~11.2 kg`, регионал Qyzylorda (`08.12.2026`), **`PulSim`**, благодарность **Celestial**, созвоны и бюджет уже собраны в **`portfolio/data.json`** и **`assets/logos/`**.

В репозитории установлен обновлённый скилл **`ftc-portfolio-design` (V3 — YAKU × Figma-Master Editorial System)** с 4 модульными справочниками и 8 визуальными эталонами `ref_01..08` (без копирования розового цвета или чужого текста — в оригинальном **Cosmic Electric Cobalt** стиле Pulsar!).

Просто скопируйте и вставьте текст ниже в **Claude Code / Claude Opus** в папке `c:\Users\Batyrzhan\Documents\projects\ftc`:

```text
Ты выступаешь как Senior Editorial Designer / Figma Master + FTC Engineering Judge.
Твоя задача — с нуля перепроектировать и сгенерировать `c:\Users\Batyrzhan\Documents\projects\ftc\portfolio_38924.pdf` (ровно 16 страниц A4: Обложка + 15 страниц на английском языке) на уровне Worlds-портфолио YAKU #19162, но в 100% оригинальной эстетике команды Pulsar #38924 (Cosmic Electric Cobalt, без мадженты YAKU и без шаблонных SaaS-карточек).

### ШАГ 1 — Изучи скилл, плейбуки и визуальные эталоны
Прочитай целиком:
1. `.claude/skills/ftc-portfolio-design/SKILL.md` (главный дизайн-скилл V3 — соблюдай все 7 законов!).
2. Все 4 плейбука в `.claude/skills/ftc-portfolio-design/references/`:
   - `figma-tokens-and-grid.md`
   - `yaku-page-blueprints.md`
   - `svg-infographics-kit.md`
   - `visual-qa-and-pipeline.md`
3. `portfolio/data.json` (единственный источник фактов; НИЧЕГО не выдумывать!) и `.claude/skills/ftc-engineering-portfolio/SKILL.md`.

ОБЯЗАТЕЛЬНО визуально открой через `Read` ВСЕ 8 лёгких дизайн-эталонов в `assets/design/refs/`:
- `ref_01_yaku_cover_sketch.jpg` (обложка со стиппл-бумагой и CAD-скетчем)
- `ref_02_yaku_robot_anatomy.jpg` (анатомия робота с изогнутыми стрелками)
- `ref_03_yaku_subsystem_story.jpg` (3 парящих 3D-рендера + нарратив подсистемы)
- `ref_04_yaku_split_p01_p02.jpg` (зеркальный 50/50 split разворота + сетевой граф и цикл)
- `ref_05_yaku_timeline_outtake_p03_p05.jpg` (насыщенный кобальтовый градиент: таймлайн и флагман-шутер)
- `ref_06_yaku_white_editorial_p07_p08.jpg` (чистый белый разворот: контурный заголовок + вертикальный watermark `BASE`)
- `ref_07_yaku_teleop_auto_p09_p11.jpg` (непрерывная 3-страничная волна `TELEOP / AUTONOMOUS` + векторные схемы `WITHOUT vs WITH`)
- `ref_08_yaku_outreach_charts_p12_p17.jpg` (Nightingale Rose бюджета, кобальтовые баннеры `PulSim`, 2-кольцевой Sunburst охвата)
*(Никогда не открывай сырые многомегабайтные PDF через Read!)*

### ШАГ 2 — Жёсткие Figma-требования (Anti-Cookie-Cutter & Anti-Vibecode)
1. **НЕ делай одинаковые рамки/плашки `.glass-sheet` поверх тёмного фона на всех 15 страницах!** Строго следуй полярности разворотов из `yaku-page-blueprints.md`:
   - `00` Stipple CAD Sketch → `01` 50/50 White|Cobalt → `02` Inverse 50/50 Cobalt|White → `03` Full Cobalt Timeline → `04` Soft Ice-Sky Anatomy → `05` Full Cobalt Flagship Shooter → `06` Ice-Sky + левая полоса `INTAKE` → `07` Pure White + полый контурный заголовок `TURRET & TRANSFER` → `08` Pure White + гигантский `BASE` → `09–11` непрерывная 3-страничная волна `TELEOP / AUTONOMOUS` → `12` Mentors + Nightingale Budget Rose → `13` PulSim с кобальтовыми баннерами → `14` Supporting Local FIRST + 2-круговой Sunburst → `15` Community, Celestial Spotlight & Legacy.
2. **Читаемость ≥ 9.5 pt (цель 10–10.5 pt Montserrat):** НИКОГДА не сжимай текст до 7–8.5 pt — лучше сократи формулировки под лимит слов каждой страницы, чтобы на листе оставалось `25–35%` чистого воздуха. Ключевые механизмы и цифры в тексте выделяй `<strong class="accent">` (`#0F4BE6` на светлом, `#FFFFFF` на кобальте).
3. **Крупная зеркальная нумерация разворотов:** На чётных страницах (`2,4..14`) огромный номер + звезда `pulsar_logo*.png` в левом нижнем углу; на нечётных (`1,3..15`) — в правом нижнем углу; `38924` в противоположном углу.
4. **Чистая графика (`portfolio/preprocess_images.py`):** Вырежи белый прямоугольный фон у CAD-рендеров (`remove_white_bg_rgba`), перекрась все фиолетовые узлы V2.1–V2.4 в Pulsar Cobalt `#1A5CE0` (`violet_to_pulsar_blue`), сделай кобальтовый duotone для фонов 50/50 сплитов (`make_cobalt_duotone`), обрежь Safari/Dock/YouTube и русские заголовки на старых картинках.
5. **Обязательные векторные SVG-диаграммы (`svg-infographics-kit.md`):** Сеть подкоманд (P01), Cycle-кольцо (P02), 6 непересекающихся изогнутых стрелок Безье (P04), схемы `WITHOUT vs WITH` и FSM (P09–11), полярная роза бюджета Nightingale (P12), двойной Sunburst охвата (P14) и векторные QR-коды.

### ШАГ 3 — Компиляция и жёсткий Visual QA по разворотам
1. Перепиши `portfolio/preprocess_images.py`, `portfolio/styles.css`, `portfolio/build_portfolio.py` и собери `c:\Users\Batyrzhan\Documents\projects\ftc\portfolio_38924.pdf` через Headless Chrome (`visual-qa-and-pipeline.md`).
2. Запусти PyMuPDF-аудит: ровно `16` страниц A4, встроенный `Montserrat`, размер `≤ 30 МБ`, `0` мелких текстов `< 8.4 pt`, `0` упоминаний `TODO`/`SPEC`/`CALC`/`NaN` и НИ ОДНОГО упоминания "Inspire" вместо **`PulSim`**.
3. Сгенерируй 8 парных разворотов `portfolio/preview/spread_00_01.jpg .. spread_14_15.jpg`, открой КАЖДЫЙ разворот через `Read` и проверь по 12-пунктному чеклисту из `visual-qa-and-pipeline.md`. Исправь малейшие пересечения, наложения текста или перекосы до идеального журнального результата.
```
