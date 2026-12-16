# Privacy in the preview

The defaults below describe **new** Prague profiles. Existing explicit choices can survive an upgrade. Inspect `about:policies` and the protection settings for the profile you are actually testing.

| Area | Default and boundary |
| :--- | :--- |
| Tracking | Strict protection, Global Privacy Control and query stripping enabled. Not every site respects a privacy signal. |
| Connections | HTTPS-Only on, search suggestions and speculative connections reduced. The search engine still receives a search you submit. |
| Accounts | Mozilla account sign-in, studies and telemetry upload disabled by project policy. No Prague sync service. |
| Widgets | Seven local widgets. A note is held in the current tab, not synced. The scratchpad is disabled in private windows. This is not secure erasure. |
| Rail | Opening the panel does not automatically open a remote AI provider. External services have their own terms and network behavior. |
| Private mode | Uses a separate on-disk profile and private window, not a RAM-only sandbox. Sites can still see the connecting IP. |

**Connections still happen.** Security and compatibility services, extension checks, push or media components may contact external infrastructure. Traffic is not the same thing as telemetry. Prague is not a VPN and does not promise anonymity, zero network traffic or zero writes to disk. The browser application itself has no automatic security update channel yet.

[Policy](../config/policies.json) · [Base prefs](../config/user-prefs.json) · [Staging overrides](../prepare.py) · [Strict-mode integration](../stage-home/privacy.py) · [First-run placement](../stage-rail/first-run.prefs)

## Русский

Это настройки **нового** профиля. В старом профиле проверьте режим защиты вручную. В `about:policies` можно посмотреть действующие политики.

- По умолчанию включены строгая защита от отслеживания, режим «Только HTTPS», Global Privacy Control и удаление части меток из ссылок. Поисковик видит отправленный запрос.
- Выключены отправка телеметрии, исследования, сетевые поисковые подсказки и вход в аккаунт Mozilla. Собственного сервера синхронизации у Prague нет.
- Виджеты работают локально. Черновик существует в текущей вкладке и недоступен в приватном окне. Закрытие вкладки не означает гарантированного уничтожения данных.
- Приватное окно использует отдельный профиль на диске. Сайты видят IP соединения. Prague не заменяет VPN.
- Службы защиты, проверка расширений, уведомления и медиакомпоненты могут обращаться к сети. Сам браузер пока не получает обновления безопасности автоматически.
