# Рабочее окружение Fedora Linux 44

Fedora 44 используется только для аудита, host-тестов и подготовки артефактов.
**Сборка IPA на Fedora невозможна**: нет Apple SDK, `xcrun`, `ldid`, `vtool`,
`codesign`. Собранная на Linux ARM64 библиотека не является iOS-библиотекой.

## Проверенное состояние (12.12.2026)

| Пакет / утилита | Статус |
|---|---|
| git 2.56.1, cmake 4.3.0, ninja 1.13.2, make 4.4.1 | установлены |
| gcc/g++ 16.2.1, python3 3.14.10, curl, jq, unzip, zip, patch | установлены |
| autoconf 2.72, automake 1.18.1, libtool 2.5.4, openssl-devel 3.5.9 | установлены |
| clang, git-lfs, wget, nasm, yasm, zlib-devel | **не установлены** |
| ldid, vtool, xcrun, java x86_64 | отсутствуют / не подходят для iOS |

## Установка недостающих пакетов (по желанию)

Команды не выполнялись автоматически — права root и сеть остаются за владельцем:

```bash
sudo dnf upgrade --refresh
sudo dnf install -y clang git-lfs wget nasm yasm zlib-devel
```

## Воспроизводимые проверки на хосте

```bash
./scripts/inspect-project.sh                 # аудит структуры без изменений
python3 scripts/check_minecraft_versions.py  # официальные метаданные версий
bash -n scripts/inspect-project.sh
python3 -m py_compile scripts/check_minecraft_versions.py
```

Эти проверки **не** доказывают работу iOS-приложения.

## Кросс-компиляция

На Fedora можно проверять переносимый C/C++-код и скрипты, но `Makefile`
передаёт `-target arm64-apple-ios` и `-F<SDK>/System/Cryptexes/...`, что
требует реальный iPhoneOS.sdk. Попытка собрать `make native` на Fedora
завершится ошибкой конфигурации или линковки и не даст пригодный IPA.
Правильный путь — `docs/BUILD_IOS.md` и GitHub Actions.

## Что делается на Fedora

- клонирование и обновление submodules;
- редактирование кода и документации, небольшие логические коммиты;
- генерация таблиц совместимости из официальных манифестов;
- статические проверки и проверка YAML/скриптов;
- подготовка инструкций для владельца (секреты, подпись, установка).
