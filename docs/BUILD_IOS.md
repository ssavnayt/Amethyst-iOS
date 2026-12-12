# Сборка iOS-артефакта (без физического Mac)

## Реальная схема сборки

Проект **не использует** Xcode schemes: в `Amethyst.xcodeproj` нет ни одного
`PBXNativeTarget`, ни одного `.xcscheme`. Сборка выполняется через `Makefile`:

```bash
gmake -j$(sysctl -n hw.ncpu) dsym package PLATFORM=2
```

Результат (шаблон имён из Makefile):

- `artifacts/org.angelauramc.amethyst-1.0-ios.ipa` — unsigned / ad-hoc prepared;
- `artifacts/org.angelauramc.amethyst-1.0-ios-trollstore.tipa` — с `TROLLSTORE_JIT_ENT=1`;
- `artifacts/org.angelauramc.amethyst.slimmed-1.0-ios*.ipa` — без JRE в бандле;
- `artifacts/AngelAuraAmethyst.dSYM`, `artifacts/java_runtimes.zip`.

## Готовый CI

`.github/workflows/ios-build.yml`:

- `workflow_dispatch` (с флагом `RELEASE=1`), `push` в `pojav-air-edition`,
  а также `workflow_call` для release workflow;
- `runs-on: macos-15` (GitHub-hosted), без self-hosted runner и без sudo-секрета;
- checkout с `submodules: recursive`;
- явный выбор Xcode из `/Applications/Xcode*.app` через `DEVELOPER_DIR`,
  печать `xcodebuild -version`, проверка `iPhoneOS.sdk >= 14.0`;
- `brew install make ldid`, `actions/setup-java@v4` (Temurin 8) для boot JDK;
- `BOOTJDK="$JAVA_HOME/bin"` передаётся явно;
- сборка, `SHA256SUMS`, `build-metadata.json`, загрузка артефактов.

`.github/workflows/release.yml` срабатывает на тег `v*`, переиспользует сборку
и отказывается публиковать Release, если IPA не найден.

**Статус:** workflow'ы проверены локально парсингом YAML, но **не запускались**
в GitHub Actions (нет доступа к репозиторию/токену). Успешная сборка не
заявляется.

## Локальная сборка на macOS (если он появится)

```bash
brew install cmake ninja make ldid
# JDK 8 нужен как bootstrap-компилятор JavaApp
export JAVA_HOME=$(/usr/libexec/java_home -v 1.8)
git submodule update --init --recursive
gmake -j$(sysctl -n hw.ncpu) dsym package PLATFORM=2 BOOTJDK="$JAVA_HOME/bin"
```

Проверка артефакта:

```bash
file artifacts/Payload/AngelAuraAmethyst.app/AngelAuraAmethyst   # arm64
shasum -a 256 artifacts/*.ipa
```

## Подпись: требуется действие владельца

Unsigned IPA **не готов к прямой установке**. Для варианта B (подписанный IPA)
нужны Dream/Apple Developer сертификат и provisioning profile. Безопасный
порядок:

1. Создать в репозитории GitHub Actions Secrets:
   - `SIGNING_CERTIFICATE` (base64 `.p12`);
   - `SIGNING_CERTIFICATE_PASSWORD`;
   - `SIGNING_PROVISIONING_PROFILE` (base64 `.mobileprovision`);
   - `SIGNING_TEAM_ID`, `SIGNING_IDENTITY`.
2. **Не** коммитить сертификаты и профили в Git и **не** печатать их в логи.
3. Импортировать сертификат в keychain раннера, передать Makefile
   `TEAMID`, `SIGNING_TEAMID`, `PROVISIONING=<path>`; тогда `make package`
   выполнит `codesign` через `METHOD_CODESIGN`.
4. Проверить `codesign -dvvv` и `security verify` перед публикацией.

Эти шаги намеренно **не включены** в workflow: без реальных секретов и проверки
на устройстве это было бы имитацией подписи. Секреты в чат/issue не отправлять.

## Известные особенности upstream-скриптов

- `METHOD_PACKAGE` жёстко использует имя `org.angelauramc.amethyst-*` даже при
  изменении Bundle ID — при ребрендинге имена файлов надо править вместе с
  entitlements (`application-identifier`).
- `METHOD_JAVA_UNPACK` при `RUNNER=1` ожидает готовые `jre*.tar.xz` в `depends/`;
  в портативном workflow `RUNNER` оставлен по умолчанию (0), поэтому JRE
  скачиваются с `assets.angelauramc.dev`.
- `ldid` нужен даже при `PLATFORM=2` (цель `payload` делает `ldid -S`);
  `vtool` вызывается только для платформ, отличных от iOS.
