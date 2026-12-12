# Установка IPA на iPad Air 2 (iPadOS 15)

## Статус до установки

Собранный артефакт: `org.angelauramc.amethyst-1.0-ios.ipa`,
191 967 043 B, SHA-256
`3e58737cd0499301dae35d3ad2662d0440ba6eced44676f0a34401335f8132ef`
(run `48987554694`). Он **unsigned / ad-hoc prepared** и не установится
напрямую: требуется совместимый метод подписи и возможность JIT. Реальная
установка **не выполнялась**, совместимость с конкретным билдом iPadOS 15
не проверена.

## Подтверждённые факты

- Минимальная версия Amethyst: **iOS/iPadOS 14.0**; iPad Air 2 указан в README
  как минимально поддерживаемое устройство. iPadOS 15 формально подходит.
- TrollStore: согласно официальному README, поддерживаются версии
  **14.0 beta 2 – 16.6.1, 16.7 RC (20H18) и 17.0**. Диапазон iPadOS 15 в него
  входит, но конкретный способ установки TrollStore зависит от точной сборки
  системы — проверьте его по https://ios.cfw.guide/installing-trollstore.
- Ограничение entitlements, описанное в README TrollStore для A12+
  (`dynamic-codesigning` и др.), на A8X не распространяется, но это **не**
  означает, что JIT работает без дополнительных действий.
- Upstream использует entitlement'ы `get-task-allow`,
  `com.apple.developer.kernel.increased-memory-limit`,
  `com.apple.private.memorystatus` (см. `entitlements.sideload.xml`).

## Возможные пути (требуют проверки владельцем)

| Метод | Что проверить |
|---|---|
| TrollStore + `.tipa` (`TROLLSTORE_JIT_ENT=1`) | точная версия iPadOS, совместимость метода установки, persistence helper |
| AltStore / SideStore | UDID-зависимая подпись, JIT-метод (AltServer / StikDebug), срок действия сертификата |
| Apple Developer signing | development certificate с `get-task-allow`, provisioning profile, team ID |
| Jailbreak | только для устройств, не используемых в повседневном режиме (по warning upstream README) |

Сторонние сервисы подписи с distribution-сертификатами upstream **не
поддерживает**: приложению нужны capabilities, которые они не дают.

## Не делается

- Не обещается работа TrollStore «наверняка» без проверки точной сборки iPadOS.
- Не применяются обходы безопасности, чужие сертификаты и профили.
- Не публикуются пользовательские данные и логи авторизации.

## Чек-лист после установки

1. Запуск приложения, загрузка JRE, включение JIT.
2. Выбор контрольной версии, загрузка assets/natives, создание мира.
3. Загрузка чанков, сенсорное управление, смена рендерера, выход и повторный запуск.
4. Замеры по `docs/PERFORMANCE_TESTING.md` в одинаковых условиях.
5. Фиксация результата в таблице: `работает` / `с ограничениями` /
   `не запускается` / `не проверено`.
