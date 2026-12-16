// SPDX-License-Identifier: MPL-2.0
export const repository = 'https://github.com/mintovskoy/Prague'
export const site = 'https://prague-web.pages.dev'

// [Russian, English]. Render the current language as ordinary HTML; the
// alternative stays inert until the visitor switches, even on file://.
export const copy = {
  title: ['Prague · Браузер с открытым кодом', 'Prague · Open-source browser'],
  description: [
    'Настольный браузер на Gecko со строгой защитой от отслеживания, гибким интерфейсом и семью локальными виджетами. Работает без аккаунта.',
    'A desktop browser built on Gecko with strict tracking protection, a customizable interface and seven local widgets. No account needed.',
  ],
  skip: ['К содержанию', 'Skip to content'],
  nav: [
    ['Обзор', 'Overview'], ['Приватность', 'Privacy'], ['Виджеты', 'Widgets'], ['Версии', 'Releases'],
  ],
  heading: ['Браузер с открытым кодом', 'An open-source browser'],
  intro: [
    'Строгая защита от трекеров включена с первого запуска. Настройте панели, поиск и новую вкладку без регистрации.',
    'Strict tracking protection is on from the start. Customize your toolbar, search engine and new tab without signing up.',
  ],
  explore: ['Посмотреть браузер', 'Explore Prague'],
  source: ['Исходный код', 'Source code'],
  mode: ['Панель вкладок', 'Tab bar'],
  placement: ['Положение панели вкладок', 'Tab bar position'],
  capture: ['Снимок экрана Prague для Windows', 'Prague for Windows screenshot'],
  enlarge: ['Увеличить', 'Enlarge'],
  close: ['Закрыть', 'Close'],
  edges: [
    ['left', ['Слева', 'Left'], ['Окно Prague с вкладками слева', 'Prague with tabs on the left']],
    ['top', ['Сверху', 'Top'], ['Окно Prague с вкладками сверху', 'Prague with tabs at the top']],
    ['right', ['Справа', 'Right'], ['Окно Prague с вкладками справа', 'Prague with tabs on the right']],
    ['bottom', ['Снизу', 'Bottom'], ['Окно Prague с вкладками снизу', 'Prague with tabs at the bottom']],
  ],
  highlights: [
    ['shield', ['Меньше слежки', 'Less tracking'], [
      'Prague блокирует известные трекеры. Сетевые подсказки отключены: пока вы печатаете, Prague не отправляет текст поисковику.',
      'Prague blocks known trackers. Online suggestions are off, so Prague doesn’t send your text to a search engine as you type.',
    ]],
    ['memory', ['Контроль памяти', 'Memory controls'], [
      'Найдите вкладку, которая занимает много памяти, и выгрузите её. Она останется в списке и загрузится заново, когда вы вернётесь.',
      'Find a memory-hungry tab and unload it. It stays in your tab list and reloads when you return.',
    ]],
    ['layout', ['Своя раскладка', 'Your own layout'], [
      'Перенесите вкладки к любому краю окна. Даже со свёрнутой панелью можно искать вкладки, открывать закладки и журнал.',
      'Place tabs on any edge of the window. Tab search, bookmarks and history stay accessible even with the sidebar closed.',
    ]],
  ],
  privacy: ['Что уходит в сеть?', 'What goes online?'],
  privacyIntro: [
    'Для работы в Prague не нужен аккаунт. В новом профиле уже включены строгая защита от отслеживания и режим «Только HTTPS».',
    'You can browse without an account. New profiles start with strict tracking protection and HTTPS-Only Mode enabled.',
  ],
  questions: [
    [['Кто видит мой поисковый запрос?', 'Who sees my search?'], [
      'По умолчанию поиск работает через DuckDuckGo. Сетевые подсказки отключены. Когда вы отправляете запрос, его получает выбранный поисковик.',
      'DuckDuckGo is the default. Online suggestions are off. When you submit a search, the engine you choose receives the query.',
    ]],
    [['Отправляет ли Prague телеметрию?', 'Does Prague send telemetry?'], [
      'Отправка телеметрии и участие в исследованиях отключены. Проверить эти параметры можно в открытом коде проекта.',
      'Telemetry uploads and participation in studies are disabled. You can check both settings in the project source.',
    ]],
    [['Что видят сайты?', 'What can websites see?'], [
      'Сайты видят IP вашего подключения. Prague передаёт им сигнал Global Privacy Control с просьбой не продавать и не передавать ваши данные. Это не гарантирует анонимность.',
      'Sites see your IP address. Prague sends a Global Privacy Control signal asking them not to sell or share your data. This does not make you anonymous.',
    ]],
    [['Остаются ли фоновые подключения?', 'Are there background connections?'], [
      'Да. Например, браузер обращается к службам безопасности, чтобы обновить настройки защиты и списки опасных сайтов.',
      'Yes. For example, the browser contacts security services to refresh protection settings and lists of unsafe websites.',
    ]],
  ],
  privacySource: ['Проверить настройки в коде', 'Review the settings in code'],
  widgetTitle: ['Новая вкладка под ваши задачи', 'A new tab for your routine'],
  widgetIntro: [
    'Семь виджетов работают локально. Оставьте нужные, поменяйте их местами или скройте все сразу. Порядок сохранится.',
    'Seven widgets run locally. Pick the ones you need, rearrange them or hide them all. Prague remembers the order.',
  ],
  widgetChoice: ['Выберите виджет', 'Choose a widget'],
  widgets: [
    ['focus', ['Фокус', 'Focus'], ['Запустите таймер, когда пора сосредоточиться. Для этого не нужна отдельная вкладка.', 'Start a focus timer without opening another site.']],
    ['clock', ['Часы', 'Clock'], ['Выберите часовой пояс и формат времени: 12 или 24 часа.', 'Choose a time zone and a 12- or 24-hour clock.']],
    ['week', ['Неделя', 'Week'], ['Сверьтесь с календарём или перелистните неделю, чтобы выбрать подходящий день.', 'Check this week’s dates or flip ahead to find a day that works.']],
    ['draft', ['Черновик', 'Scratchpad'], ['Запишите мысль на время работы. Текст исчезнет при перезагрузке или закрытии вкладки. В приватном окне черновик недоступен.', 'Jot down a thought for now. Closing or reloading the tab clears the text. Scratchpad is unavailable in private windows.']],
    ['calculator', ['Калькулятор', 'Calculator'], ['Разделите счёт или сложите расходы прямо на новой вкладке.', 'Split a bill or add up expenses right on your new tab.']],
    ['converter', ['Конвертер', 'Converter'], ['Переведите значение из одних единиц в другие без обращения к сайту.', 'Convert measurements without looking them up online.']],
    ['progress', ['Ход времени', 'Time progress'], ['Посмотрите, какая часть дня, месяца или года уже прошла.', 'See how much of the day, month or year has passed.']],
  ],
  versionsTitle: ['Версии Prague', 'Prague releases'],
  availability: [
    'Тестируем версию для Windows. Публичного установщика и автоматических обновлений пока нет. Исходный код и инструкция по сборке уже доступны на GitHub.',
    'We’re testing the Windows version. There is no public installer or automatic updater yet. The source and build instructions are on GitHub.',
  ],
  platform: ['Система', 'Platform'],
  arch: ['Архитектура', 'Architecture'],
  status: ['Статус', 'Status'],
  testing: ['Тестирование', 'Testing'],
  planned: ['В планах', 'Planned'],
  build: ['Как собрать', 'Build guide'],
  credits: ['Лицензия шрифта', 'Font licence'],
  up: ['Наверх', 'Back to top'],
  attribution: ['Независимый браузер на основе Gecko', 'An independent browser built on Gecko'],
}
