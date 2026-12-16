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
  demoBadge: ['Демо на сайте', 'Website demo'],
  demoNote: ['Положение панели можно изменить прямо здесь.', 'Try moving the tab bar here.'],
  newTab: ['Новая вкладка', 'New tab'],
  address: ['Введите поисковый запрос или адрес', 'Search or enter address'],
  search: ['Искать в Интернете', 'Search the web'],
  browserDemo: ['Предпросмотр новой вкладки Prague, панель можно перемещать', 'Prague new tab preview with movable tabs'],
  edges: [
    ['left', ['Слева', 'Left'], ['Окно Prague с вкладками слева', 'Prague with tabs on the left']],
    ['top', ['Сверху', 'Top'], ['Окно Prague с вкладками сверху', 'Prague with tabs at the top']],
    ['right', ['Справа', 'Right'], ['Окно Prague с вкладками справа', 'Prague with tabs on the right']],
    ['bottom', ['Снизу', 'Bottom'], ['Окно Prague с вкладками снизу', 'Prague with tabs at the bottom']],
  ],
  highlights: [
    ['privacy', ['Меньше слежки', 'Less tracking'], [
      'Prague блокирует известные трекеры. Сетевые подсказки отключены: пока вы печатаете, Prague не отправляет текст поисковику.',
      'Prague blocks known trackers. Online suggestions are off, so Prague doesn’t send your text to a search engine as you type.',
    ]],
    ['releases', ['Контроль памяти', 'Memory controls'], [
      'Найдите вкладку, которая занимает много памяти, и выгрузите её. Она останется в списке и загрузится заново, когда вы вернётесь.',
      'Find a memory-hungry tab and unload it. It stays in your tab list and reloads when you return.',
    ]],
    ['preview', ['Своя раскладка', 'Your own layout'], [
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
  protectionHeading: ['Защита от отслеживания', 'Tracking protection'],
  protectionMode: ['Строгая', 'Strict'],
  newProfile: ['В новом профиле', 'In a new profile'],
  protectionExplain: [
    'Блокирует больше трекеров. Если сайт работает некорректно, режим можно изменить в настройках браузера.',
    'Blocks more trackers. If a site does not work properly, you can change the mode in the browser settings.',
  ],
  httpsLabel: ['Только HTTPS', 'HTTPS-Only Mode'],
  enabled: ['Включён', 'On'],
  httpsExplain: [
    'Prague предлагает защищённое соединение. Если сайт поддерживает только HTTP, браузер предупреждает перед переходом.',
    'Prague tries a secure connection first. If a site only supports HTTP, the browser warns you before opening it.',
  ],
  privacyPreview: ['Настройки нового профиля Prague', 'Prague’s new profile settings'],
  protectionDemo: ['Обзор настроек. Здесь параметры браузера не меняются.', 'Settings overview. This page doesn’t change your browser settings.'],
  widgetTitle: ['Новая вкладка под ваши задачи', 'A new tab for your routine'],
  widgetIntro: [
    'В тестовой сборке новый профиль открывается без виджетов. Добавляйте нужные, меняйте их порядок или скройте все сразу. Ниже можно попробовать каждый.',
    'In the preview build, new profiles start without widgets. Add what you need, move widgets around or hide them all. You can try each one below.',
  ],
  widgetChoice: ['Выберите виджет', 'Choose a widget'],
  widgetLocal: ['Демо · данные не покидают страницу', 'Demo · data stays on this page'],
  enableJS: ['Включите JavaScript, чтобы попробовать инструменты прямо здесь.', 'Enable JavaScript to try the tools here.'],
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
  credits: ['Шрифт', 'Font licence'],
  photoCredit: ['Фото: Ввласенко', 'Photo: Ввласенко'],
  up: ['Наверх', 'Back to top'],
  attribution: ['Независимый браузер на основе Gecko', 'An independent browser built on Gecko'],
}
