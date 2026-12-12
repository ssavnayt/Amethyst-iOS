# Графические бэкенды: что реально есть в Amethyst

Источник — код ветки `main` (`f98c413`), а не тексты ТЗ. Признак «есть в
репозитории» **не** означает «проверено на iPad Air 2».

## Идентификаторы из `Natives/utils.h`

| Имя | Динамическая библиотека | Как появляется |
|---|---|---|
| `RENDERER_NAME_GL4ES` | `libgl4es_114.dylib` | готовая библиотека в `Natives/resources/Frameworks` |
| `RENDERER_NAME_MTL_ANGLE` | `libtinygl4angle.dylib` | цель `tinygl4angle` в `Natives/CMakeLists.txt`: `tinygl4angle.c` + `-framework libEGL` + `-framework libGLESv2` (MetalANGLE) |
| `RENDERER_NAME_MOBILEGLUES` | `libmobileglues.dylib` | `make dep_mg`, submodule `MobileGlues` (`-DMACOS=1`) |
| `RENDERER_NAME_VK_ZINK` | `libOSMesa.8.dylib` | готовая библиотека, `GALLIUM_DRIVER=zink` |

Дополнительно в `Frameworks`: `libMoltenVK.dylib`, `libshaderc.dylib`,
`libvirgl_test_server.dylib`, `liblwjgl*.dylib`, `libopenal.dylib`,
`libfreetype.dylib`, `libglapi.0.dylib`; фреймворки `libEGL`, `libGLESv2`,
`AltKit`, `CAltKit`, `UnzipKit`.

## Логика выбора

- `Natives/LauncherPreferences.m:136` — список `auto`, GL4ES, ANGLE,
  MobileGlues, Zink; используется в preferences и profile editor.
- `Natives/egl_bridge.m:51` — `auto` → GL4ES; MobileGlues/ANGLE/OSMesa
  выбирают соответствующий bridge table; для OSMesa ставится
  `GALLIUM_DRIVER=zink`; библиотека грузится через `dlopen("@rpath/...")`.
- `egl_bridge.m:80` — если OpenGL-версия запрошена как 1/2, остаётся GL4ES;
  для более высоких версий `auto` переключается на MobileGlues.
- `Natives/JavaLauncher.m:254` — отдельный workaround: для `auto` подставляется
  MetalANGLE (комментарий: «только для 1.20.2+»).
- `egl_bridge.m:105` — при `GLFW_NO_API` возвращается Metal layer
  (`SurfaceViewController.surface.layer`): экспериментальный путь для Vulkan-кода.

**Вывод:** селектор рендерера уже существует; добавлять «фиктивный»
переключатель не нужно. LTW в коде отсутствует — пункт ТЗ про LTW не может быть
реализован честно без портирования.

## Лицензии (по README upstream)

GL4ES — MIT; Mesa — MIT; MetalANGLE — BSD-2; MoltenVK — Apache-2.0;
LWJGL3 — BSD-3; LWJGLX — лицензия не указана в README (требует проверки);
shaderc — Apache-2.0; NRFileManager — MPL-2.0; UnzipKit — BSD-2;
fishhook — BSD-3; Caciocavallo — GPL-2; Zulu JDK — GPL-2+CE.
Amethyst — GPL-3.0. NOTICE/LICENSE сохраняются без изменений.

## Что проверено, а что нет

| Утверждение | Статус |
|---|---|
| Библиотеки присутствуют в дереве и упаковываются в payload | проверено чтением кода и `find` |
| Селектор рендерера реально сохраняется в профилях | проверено чтением кода |
| GL4ES работает на A8X с iPadOS 15 | **не проверено на устройстве** |
| MetalANGLE создаёт desktop GL-контекст на A8X | **не проверено** |
| MobileGlues адаптирован под iOS (`libmobileglues.dylib`) | сборка не запускалась; в репозитории есть iOS-библиотеки SPIRV |
| Zink → Vulkan → MoltenVK → Metal даёт рабочий OpenGL на A8X | **не проверено**; наличие `.dylib` не доказывает путь |
| Поддержка LTW | отсутствует в исходниках |
| 60–70 FPS | **не измерялось**, не заявляется |

## Что делать дальше

1. Получить IPA из CI и установить его на iPad Air 2.
2. Для каждой контрольной версии прогнать все доступные бэкенды по
   `docs/PERFORMANCE_TESTING.md`, записывая ошибки контекста и артефакты.
3. Обновить эту таблицу реальными результатами; только после этого включать
   или исключать бэкенды в UI-настройках.
