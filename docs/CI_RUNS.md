# Фактические запуски CI (Pojav Air Edition)

Все данные ниже получены из GitHub Actions и из скачанных артефактов,
а не из предположений. Репозиторий: `ssavnayt/Amethyst-iOS` (fork
`AngelAuraMC/Amethyst-iOS`), runner `macos-15-arm64` (GitHub-hosted).

## Журнал запусков

| Run | Commit | Ветка | Итог | Причина |
| --- | --- | --- | --- | --- |
| [48985889005](https://github.com/ssavnayt/Amethyst-iOS/actions/runs/48985889005) | `9d3826f` | `pojav-air-edition` | failure | `actions/setup-java` + Temurin 8: нет сборки JDK 8 под macOS arm64 |
| [48986133504](https://github.com/ssavnayt/Amethyst-iOS/actions/runs/48986133504) | `9d3826f` | `main` | failure | тот же дефект |
| [48986449241](https://github.com/ssavnayt/Amethyst-iOS/actions/runs/48986449241) | `293322a` | `pojav-air-edition` | failure | `JavaLauncher.m`: нет Mach-заголовков, Clang 16+ считает неявные объявления ошибкой |
| [48986825751](https://github.com/ssavnayt/Amethyst-iOS/actions/runs/48986825751) | `293322a` | `main` | cancelled | ручной дубль на заведомо падающем коде |
| [48987063561](https://github.com/ssavnayt/Amethyst-iOS/actions/runs/48987063561) | `4dbb751` | `pojav-air-edition` | failure | Xcode 16.4 / SDK 18.5: нет `UIBarButtonItem.sharesBackground` |
| **[48987554694](https://github.com/ssavnayt/Amethyst-iOS/actions/runs/48987554694)** | **`7a758a4`** | **`pojav-air-edition`** | **success** | — |

Исправления, которые потребовались:

1. `293322a` — `distribution: zulu` вместо `temurin` для boot JDK 8.
2. `4dbb751` — `<mach/mach.h>`, `<mach/task.h>`, `<mach/thread_status.h>`,
   `<mach/exception_types.h>` в `Natives/JavaLauncher.m`.
3. `2302c9e` — `UIBarButtonItem.sharesBackground` под
   `#if __IPHONE_OS_VERSION_MAX_ALLOWED >= 260000`.
4. `7a758a4` — выбор новейшего установленного Xcode (`sort -V`) и input
   `xcode` для фиксации версии; по умолчанию берётся `Xcode_26.3.app`.

## Успешный запуск `48987554694`

- Конфигурация: `PLATFORM=2` (iOS), `RELEASE=0` (Debug), `SLIMMED=0`.
- Xcode 26.3 (17C529), iPhoneOS SDK 26.2.
- Длительность job'а: ≈4 минуты 15 секунд.
- Артефакты:
  - `pojav-air-ipa-unsigned` (artifact id `16622681323`, zip 189 019 193 B);
  - `pojav-air-build-metadata` (artifact id `16622516614`, zip 156 541 250 B).
- Срок хранения артефактов GitHub Actions — 90 дней.

## Проверка скачанного IPA (выполнена локально)

Файл: `org.angelauramc.amethyst-1.0-ios.ipa`, 191 967 043 B.

```
sha256  3e58737cd0499301dae35d3ad2662d0440ba6eced44676f0a34401335f8132ef
```

Совпадает с `SHA256SUMS` из artifact'а и с `build-metadata.json`.

Дополнительно проверено:

- `Payload/AngelAuraAmethyst.app/AngelAuraAmethyst` —
  `Mach-O 64-bit arm64 executable` (PIE, DYLDLINK);
- `Info.plist`:
  - `CFBundleIdentifier = org.angelauramc.amethyst`;
  - `MinimumOSVersion = 14.0`;
  - `UIDeviceFamily = [1, 2, 3]` (iPhone / iPad / Apple TV);
- `Frameworks/`: `libgl4es_114.dylib`, `libmobileglues.dylib`,
  `libtinygl4angle.dylib`, `libOSMesa.8.dylib`, `libMoltenVK.dylib`,
  `libvirgl_test_server.dylib`, `libglapi.0.dylib`, `libopenal.dylib`,
  `libshaderc.dylib`, `libspirv-cross-c-shared.0.dylib` и др.;
- `libs/`: `launcher.jar`, `lwjgl.jar`, `patchjna_agent.jar`,
  `arc_dns_injector.jar`, `gson-2.13.1.jar`, `jsr305.jar`;
- `java_runtimes/`: `java-8-openjdk`, `java-17-openjdk`, `java-21-openjdk`,
  `java-25-openjdk`;
- `_CodeSignature/CodeResources` присутствует — это ad-hoc подпись `ldid`,
  **не** подпись Apple Developer и не установочный профиль.

Размер распакованного `.app`: ≈523 МБ.

## Что этим запуском НЕ доказано

- Приложение не устанавливалось и не запускалось на iPad Air 2 (iPadOS 15).
- JIT, запуск JVM, вход в игру, рендеринг через GL4ES/MobileGlues/Zink
  не проверялись — для всего этого нужен физический девайс.
- FPS, потребление памяти и совместимость с модами не измерялись.
- Это Debug-сборка (`RELEASE=0`); release-вариант появится в
  tag-driven workflow `release.yml`.
