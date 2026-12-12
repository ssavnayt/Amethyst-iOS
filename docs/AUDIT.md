# Технический аудит Pojav Air Edition (Фаза 0)

Дата: 2026-12-12. Все нижеприведённые факты получены командами в этой среде;
предположения помечены как таковые. Фактический код репозитория считается
источником истины, а не текст исходного ТЗ.

## 1. Окружение

| Проверка | Результат |
|---|---|
| `/etc/os-release` | `Fedora Linux 44 (Workstation Edition)`, x86_64 |
| `uname -srm` | `Linux 7.1.10-200.fc44.x86_64 x86_64` |
| `git --version` | 2.56.1 |
| `cmake --version` | 4.3.0 |
| `ninja --version` | 1.13.2 |
| `make --version` | 4.4.1 |
| `gcc --version` | 16.2.1 |
| `python3 --version` | 3.14.10 |
| `jq` | установлен |
| **Отсутствуют** | `clang`, `git-lfs`, `wget`, `nasm`, `yasm`, `zlib-devel`, `gh`, `ldid`, `vtool`, `xcrun` |
| `java` / `javac` | присутствуют (:x86_64, **не** iOS/arm64 JRE) |

Вывод: Linux-хост пригоден для аудита, host-тестов, генерации метаданных и
управления Git. Он **не может** произвести валидный IPA: нет Apple SDK,
`xcrun`, `ldid`, `vtool`, `codesign`.

## 2. Базовый репозиторий

- URL: `https://github.com/AngelAuraMC/Amethyst-iOS.git`, доступен (`git ls-remote`).
- HEAD `main`: `f98c4133c72d39e06ceac42b57cc4477c52105fc` — `[controls] Add updated control scheme by rkxspace`.
- Клонирован локально в `/home/alobab/Pojav-Air-Edition`; создана ветка `pojav-air-edition`.
- Лицензия: **GNU GPL v3** (файл `LICENSE`, 35 156 байт). Производная должна
  сохранять лицензию и авторские уведомления.
- Ветки, Relevant для ТЗ: `renderer/mgl`, `renderer/mobileglues`,
  `renderer/virgl`, `renderer/zink`, `renderer/zink_no_swapchain`,
  `2.2.x-legacy`, `feat/swiftui_rewrite`, `staging`.
- Submodules (инициализированы рекурсивно): `AFNetworking`,
  `DBNumberedSlider`, `fishhook`, `MobileGlues` (+ его `glm`, `perfetto`,
  `xxhash`, `FastSTL`). Все зафиксированы на конкретных коммитах.

## 3. Фактическая сборочная система — важное расхождение с ТЗ

`Amethyst.xcodeproj/project.pbxproj` содержит **0** `PBXNativeTarget` и **0**
`xcshareddata/xcschemes/*.xcscheme`. Это проект-контейнер для подсветки кода,
а не сборочный проект. Реальная сборка — `Makefile` + CMake-кросс-компиляция:

- `make native` → CMake с `-DCMAKE_SYSTEM_NAME=Darwin`,
  `-DCMAKE_SYSTEM_PROCESSOR=aarch64`, `-DCMAKE_OSX_SYSROOT=<iPhoneOS.sdk>`,
  `-DCMAKE_OSX_DEPLOYMENT_TARGET=14.0`, `-DCMAKE_C_FLAGS="... -mcpu=apple-a8 ..."`.
- `make java` → `JavaApp/Makefile`, boot JDK **8** (`BOOTJDK`).
- `make dep_mg` → сборка `libmobileglues.dylib` из submodule MobileGlues
  (`-DMACOS=1`), плюс использование **`Natives/external/MobileGlues/src/main/cpp/libraries/ios/`**
  (предварительно собранные iOS/arm64 библиотеки SPIRV/SPIRV-Tools/glslang).
- `make jre` → загрузка JRE 8/17/21/25 из
  `https://assets.angelauramc.dev/openjdk/ios-arm64/jre*-ios-aarch64.zip`.
- `make assets` → `xcrun actool --platform iphoneos --minimum-deployment-target 14.0`.
- `make payload` → `ldid` подпись entitlements; `vtool` для смены platform
  (только для не-iOS PLATFORM).
- `make package` → `zip` IPA/TIPA; `make dsym` → `dsymutil`.

Следствия:

1. Утверждение ТЗ «найти Xcode project/workspace и схемы» не имеет смысла:
   схем не существует. Нельзя выдумывать имена схем — `xcodebuild -scheme`
   неприменим. Контрольная сборка = `gmake ... dsym package PLATFORM=2`.
2. Минимальная версия: **iOS 14.0** (`Info.plist`, Makefile, actool), то есть
   iPad Air 2 на iPadOS 15 формально попадает в поддерживаемый диапазон.
3. Для сборки на macOS нужны: Xcode/iPhoneOS SDK ≥ 14.0, JDK 8 как boot JDK,
   `ldid`, Homebrew `make`, `zip`, `curl`, `python3`. `codesign` используется
   только при заданных `TEAMID`/`SIGNING_TEAMID`/`PROVISIONING`.
4. Upstream CI использует self-hosted runner'ы `J316sAP` (development.yml) и
   `MacStadium` (release.yml), а также `secrets.ELLIE_MINI_SECRET` для sudo.
   Fork не может рассчитывать на них — поэтому добавлен портативный workflow
   на GitHub-hosted `macos-15` без sudo и без секретов.
5. Upstream workflow использует устаревший `::set-output` и непинированные
   `actions/checkout@main`, `actions/cache@main`, `actions/upload-artifact@main`.

## 4. Графический слой (прочитано из кода, не из ТЗ)

В `Natives/utils.h` определены 4 реальных бэкенда:

| Константа | Файл | Присутствие |
|---|---|---|
| `RENDERER_NAME_GL4ES` | `libgl4es_114.dylib` | предварительно собран в `Natives/resources/Frameworks` |
| `RENDERER_NAME_MTL_ANGLE` | `libtinygl4angle.dylib` | собирается из `external/gl4es/tinygl4angle.c` + `-framework libEGL/-framework libGLESv2` (MetalANGLE, preconditioned frameworks) |
| `RENDERER_NAME_MOBILEGLUES` | `libmobileglues.dylib` | собирается `make dep_mg` submodule |
| `RENDERER_NAME_VK_ZINK` | `libOSMesa.8.dylib` | предварительно собран; `egl_bridge.m` ставит `GALLIUM_DRIVER=zink` |

Селектор уже есть: `getRendererKeys()` / `LauncherPreferencesViewController.m`
и `LauncherProfileEditorViewController.m`, с значениями `auto`, GL4ES, ANGLE,
MobileGlues, Zink. `egl_bridge.m` содержит autofallback по GL-версии.

Дополнительно в бандле: `libMoltenVK.dylib`, `libshaderc.dylib`,
`libvirgl_test_server.dylib`, `liblwjgl*.dylib`, `libopenal.dylib`,
`libfreetype.dylib`, `libglapi.0.dylib`.

**LTW в репозитории не найден** (поиск по `.m/.h/.txt` не дал совпадений).
Поэтому пункт ТЗ «добавить LTW-переключатель» был бы фиктивным.

MoltenVK/Zink присутствуют как библиотеки, но это **не доказывает** рабочий
публи OpenGL → Zink → Vulkan → MoltenVK → Metal на A8X. Требуется тест на
устройстве. `docs/GRAPHICS_BACKENDS.md` фиксирует это как непроверенное.

## 5. Java Runtime и версии Minecraft

- В Makefile загружаются JRE **8, 17, 21, 25** (iOS/arm64). HEAD-запросы
  (`curl -sIL`) ко всем четырём URL вернули **HTTP 200** (12.12.2026).
- `getSelectedJavaHome()` (`Natives/LauncherPreferences.m:101`) динамически
  повышает версию JRE до `minVersion` из version JSON. Поэтому жёстко
  зашитого «1.17+ → Java 17»: для 1.21 при `minVersion=21` будет выбран
  JRE 21. Значение `java_homes[0][1_17_newer]=17` — только стартовый выбор.
- `PLPreferences.m` задаёт `auto_ram`: 25% физической памяти без entitlements
  и 40% с `com.apple.private.memorystatus`. Для 2 ГБ это ≈512 МБ / ≈819 МБ.
  `JavaLauncher.m` проверяет непрерывный виртуальный диапазон через `mmap`.
- Реальные значения в `options.txt`: `mipmapLevels=0`, `particles=1`,
  `renderDistance=2`, `simulationDistance=5` (`MinecraftOptionUtils.m`).
  Это уже готовые «air»-значения, но они применяются как default, а не как
  именованный профиль.
- Метаданные Mojang проверены скриптом `scripts/check_minecraft_versions.py`:
  все 11 контрольных версий, включая **1.21.11**, присутствуют в манифесте;
  Java: 8 (1.16.5), 17 (1.18.2–1.20.4), 21 (1.21–1.21.11). Latest release в
  манифесте на дату проверки — `26.4`, то есть цель ТЗ 1.21.11 не является
  самой свежей версией. Результат: `docs/MINECRAFT_VERSION_METADATA.md`,
  `audit/minecraft_version_metadata.json`. **Запуск клиента не проверен.**

## 6. Реальные препятствия для сборки и релиза здесь

1. Нет macOS/Xcode, `ldid`, `vtool`, `xcrun` → IPA на этом хосте собрать
   невозможно. Нативный IPA возможен только в macOS/GitHub Actions.
2. Нет доступа к pushing/GitHub token → workflow можно подготовить и
   провалидировать локально, но нельзя запустить в этом аккаунте.
3. Нет физического iPad Air 2 → нельзя проверять FPS, память, JIT, тач-ввод,
   совместимость модов. Симулятор не заменяет устройство.
4. Нет Apple Developer сертификата / provisioning profile → подписанный IPA
   невозможен без действий владельца; секреты не запрашиваются в открытом виде.

## 7. Что сделано в этой фазе

- Клонирован upstream, инициализированы submodules, создана ветка `pojav-air-edition`.
- `scripts/inspect-project.sh` — воспроизводимый read-only аудит (запущен, вывод
  сохранён в `audit/` при необходимости повторного запуска).
- `scripts/check_minecraft_versions.py` — проверка официальных манифестов;
  сгенерированы JSON и Markdown-таблица.
- `.github/workflows/ios-build.yml` — портативная сборка на `macos-15` с
  submodules, проверкой SDK, артефактами, SHA256 и build metadata.
- `.github/workflows/release.yml` — публикация по тегу `v*` только после
  успешной сборки, отказ при отсутствии IPA.
- `docs/BUILD_FEDORA.md`, `docs/BUILD_IOS.md`, `docs/INSTALL_IPA.md`,
  `docs/GRAPHICS_BACKENDS.md`, `docs/PERFORMANCE_TESTING.md`,
  `docs/KNOWN_LIMITATIONS.md`, `docs/RELEASE_NOTES_TEMPLATE.md`.

## 8. Что НЕ сделано и почему

- Не изменён код Objective-C/Java: без сборки и устройства любые «оптимизации»
  были бы непроверенными и нарушали бы правило 6 ТЗ.
- Не добавлены профили производительности в UI: требуется компиляция и
  регрессионная проверка на железе; подготовлен только протокол измерений.
- Не создан macOS-артефакт: нет runner'а/секретов/устройства.
- Не заявлена поддержка модов, FPS или версий «работает»: нет тестов.

## 9. Следующий этап

1. Владелец: сделать fork, включить GitHub Actions, при необходимости
   добавить Secrets для подписи (точные имена — в `docs/BUILD_IOS.md`),
   запустить `workflow_dispatch` и приложить логи.
2. После получения IPA: установить на iPad Air 2 (iPadOS 15), проверить
   JIT-путь, контрольные версии, записать FPS/память по протоколу.
3. Только затем вносить изменения в код (профили, брендинг, оптимизации) с
   замером baseline и повторной сборкой.
