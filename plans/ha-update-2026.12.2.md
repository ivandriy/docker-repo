# Оновлення Home Assistant 2026.9.2 -> 2026.12.2 (Beelink)

Причина: alert orjson (https://alerts.home-assistant.io/alerts/orjson/). Уразливі всі версії до 2026.12.1 включно, у 2026.12.2 orjson замінено на meteorjson (форк від Trail of Bits).

Стан на 2026-12-11: контейнер `homeassistant` на 2026.9.2, healthy. Стек Portainer id 21 з Git (`portainer/homeassistant/docker-compose.yml`, тег там теж `2026.9.2`). Тобто стрибок через три мінорні релізи: 2026.10, 2026.11, 2026.12.

## Що з changelog зачіпає цей сетап

Перевірено по живому конфігу (`automations.yaml`, `packages/`, `.storage`, `custom_components`).

Зачіпає, але без дій з нашого боку:

- orjson -> meteorjson. Жоден custom component не імпортує orjson напряму і не тягне його в manifest. Ризик лише в залежностях самих HACS-пакетів, видно буде в логах.
- 2026.11 "Entity names". Картки без явного `name` почнуть показувати "Пристрій + сутність". Дашборди здебільшого з явними іменами, але після оновлення пройтись по вкладках.
- 2026.11 Philips Hue: ефект "None" прибрано. Пошук по конфігу: не використовується.
- 2026.11 UniFi Protect: прибрано HDR switch і UP Sense read-only сутності. Не використовуються; якщо десь лишились, HA покаже repair.
- 2026.11 Apple iCloud: виконані нагадування більше не тягнуться за замовчуванням. Нас не стосується (iCloud3 окремо).
- 2026.11 ZHA та 2026.12 ZHA, Matter, HomeKit Device: багатоканальні пристрої отримують дочірні пристрої. entity_id не змінюються, але `friendly_name` зміниться. Може зачепити шаблони, що будують текст з `friendly_name`, і HomeKit area bridges (там entity_id, тож мости не зламаються).
- 2026.12 UniFi Network: порти й розетки переїжджають у дочірні пристрої, `device_entities()` на батьківському пристрої їх більше не бачить. У нас `device_entities()` є в `automations.yaml:2527` і в `lovelace.lovelace`, але тільки для battery_notes, не UniFi. Не зачіпає.
- 2026.12 UniFi Protect 7.4: старий NVR alarm panel замінено. Автоматизації використовують `alarm_control_panel.apartment` (Alarmo), не Protect. Не зачіпає.
- 2026.11 Calendar and Sun: знак offset тепер вирішує до/після. Тригерів sun/calendar з offset немає (є лише умова `before_offset` у `automations.yaml:1862`, умови не змінились).
- 2026.10 State conditions з `for` + attribute/list: таких не знайдено.
- 2026.12 Utility Meter offset 28 днів: усі 4 лічильники EcoFlow з offset 0.
- 2026.12 Recorder: стосується тільки URL бази з `%`. У нас дефолтна SQLite.
- 2026.10 MQTT/Synology: `mqtt.publish` і `synology_dsm.reboot/shutdown` тепер тільки для адміна. У дашбордах не знайдено.
- 2026.11 Python deps: папка `/config/deps` порожня (4 KB), нічого не змінюється.
- 2026.12 Custom integrations з рядковими типами в flow: пошук по `custom_components` нічого не знайшов. Ризик лишається для старих пакетів: `smartir 1.18.1`, `unifigateway 0.3.3`, `dreame_vacuum v2.0.0b20`.

Відкриті repairs, які не блокують оновлення: reauth Synology DSM і iCloud, `openweathermap deprecated_v25`, `legacy_templates_false`, `zha inconsistent_network_settings`, сміттєві `hacs restart_required`.

## HACS стає Marketplace (2026.11)

З 2026.11 HACS вбудовано в HA як Settings -> Marketplace. Під час першого старту на новій версії HA сам мігрує HACS і видаляє інтеграцію `hacs` разом з файлами (`custom_components/hacs`). Встановлені пакети лишаються і далі оновлюються, update-сутності зберігають entity_id, назви, зони й мітки. Окремий HACS на 2026.11+ поставити вже не можна. Джерело: release notes 2026.11 і https://www.home-assistant.io/integrations/marketplace/#coming-from-hacs

Що змінюється і як це стосується нас (перевірено на живому конфігу):

- Ресурси дашбордів тепер віддаються з `/local/community/`, старі `/hacsfiles/` працюють далі. 25 ресурсів у storage мігрують самі. `configuration.yaml:8` має `frontend.extra_module_url: /hacsfiles/hass-hue-icons/hass-hue-icons.js`. Працюватиме, але після оновлення варто замінити на `/local/community/hass-hue-icons/hass-hue-icons.js`.
- `integration_entities('hacs')`, `release_summary`, іконка `hacs:hacs`: у конфігу й дашбордах не використовуються.
- Custom integrations, що читають `hass.data["hacs"]` чи `.storage/hacs.*`: таких немає.
- AppDaemon і python_scripts: не використовуються.
- Репозиторій без `hacs.json` лишиться встановленим, але без оновлень. У нас такий один: `custom-components/sensor.unifigateway 0.3.3` (останній push 2021, у YAML не налаштований, тобто фактично мертвий). Видалено 2026-12-11 через HACS (`hacs/repository/remove`), копія файлів у `~/unifigateway-backup-20261211.tgz` на Beelink.
- Власні репозиторії (Add from link) потребують GitHub-підключення через device sign-in. Своє підключення HACS зберігається.
- WebSocket `hacs/*` більше не відповідає, натомість `marketplace/*` з іншим форматом. Наш Claude MCP-сервер `home-assistant` (ha-mcp) має інструменти `ha_get_hacs_info` / `ha_manage_hacs`. Вони зламаються, доки ha-mcp не перейде на Marketplace.
- Кастомні картки: HA попросив авторів оновити їх під нову схему імен ("update your custom cards first").

Оновлення пакетів, що чекають (дані з кешу HACS): 37 з 50. Варто зробити до оновлення core, щоб нові версії вже знали про 2026.11/12:

- інтеграції: adaptive-lighting 1.32.0 -> 1.34.1, icloud3 3.7.7 -> 3.8.2, better_thermostat 1.9.2 -> 2.0.1 (мажор), battery_notes 3.7.2 -> 3.9.1, multiscrape 9.0.4 -> 9.2.1, pirate-weather 1.9.2 -> 1.9.5, alarmo 1.10.19 -> 1.10.20, ecoflow-cloud 1.7.1 -> 1.7.2, openplantbook 1.6.0 -> 2026.12.1, plant 2026.9.0 -> 2026.12.1, SmartIR 1.18.1 -> 1.18.2, ha-mcp-integration 20d2b4b -> v9.5.0, dreame-vacuum 2.0.0b20 -> 2.0.3, lun-misto-air 1.2.1 -> 1.2.2, scheduler-component 3.3.8 -> 3.3.9, huesyncbox 3.2.1 -> 3.2.4, browser_mod 3.4.1 -> 3.5.0, geekmagic 1.5.0 -> 1.13.0, frigate 5.15.6 -> 5.16.0, haghs 2.4.2 -> 2.5.0;
- картки: clock-weather-card 2.9.4 -> 3.2.0 (мажор), button-card 7.0.1 -> 7.1.1, mushroom 5.2.3 -> 5.4.0, apexcharts 2.2.3 -> 2.4.0, multiple-entity-row 4.11.1 -> 4.13.1, mini-media-player 1.16.12 -> 1.17.0, flower-card, battery-state-card, hue-like-light-card, scheduler-card, timer-bar-card, hourly-weather, formulaone-card, vertical-stack-in-card, better-thermostat-ui-card, custom-brand-icons.

## План

0. HACS на поточній 2026.9.2: оновити пакети зі списку вище (мажори better_thermostat і clock-weather-card окремо, з читанням їх release notes), один рестарт, перевірити, що все завантажилось. (`sensor.unifigateway` вже видалено.)
   - Зроблено 2026-12-11 09:30: 29 пакетів оновлено через `update.install`, `check_config` чистий, рестарт о 09:32, усі оновлені інтеграції працюють. Копія до оновлення: `~/ha-hacs-backup-20261211.tgz` на Beelink (custom_components + www/community).
   - Відкладено до оновлення core, бо нові версії вимагають новішого HA: ha-mcp-integration v9.5.0 (HA 2026.12.1), browser_mod 3.5.0 (2026.10), SmartIR 1.18.2 (2026.11), pirate-weather 1.9.5 (2026.10). Мажори окремо: better_thermostat 2.0.1 + better-thermostat-ui-card 3.4.0, clock-weather-card 3.2.0.
   - Battery Notes 3.9 переніс усі пристрої в один запис "Battery Notes" з 37 subentries, усі 183 сутності на ньому. 33 старі записи v4 лишились порожніми в стані not_loaded. Прибрати їх після оновлення core.
   - ZHA і Matter not_loaded і без жодної сутності ще до цього оновлення (Zigbee іде через zigbee2mqtt). До цього плану не стосується.
1. Pre-check без простою.
   - `docker pull ghcr.io/home-assistant/home-assistant:2026.12.2` на Beelink.
   - Прогнати `check_config` новим образом на копії конфігу без бази і без `backups/` (одноразовий контейнер, `/config` у tmp-папці). Ловить YAML, що став невалідним (state conditions, тригери), і падіння імпорту custom components.
   - Зроблено 2026-12-11: образ 2026.12.2 завантажено на Beelink (Python 3.14.10, `import orjson` веде на meteorjson 3.13.0). `check_config` на копії конфігу показав одну проблему: SmartIR 1.18.1 не завантажується, бо 2026.12 прибрав `async_track_state_change`, а через це падають три `climate` (кондиціонери). Із SmartIR 1.18.2 конфіг чистий, і всі 21 custom component імпортуються в новому образі. Лишились тільки попередження про застарілі атрибути climate у SmartIR і better_thermostat, які перестануть працювати в 2027.11. Копію видалено.
   - Висновок: SmartIR оновлюємо до 1.18.2 одразу після нового core, до перевірки кондиціонерів.
2. Бекап.
   - HA backup з UI (Settings -> System -> Backups), він знімає SQLite консистентно. Або `backup.create` з Developer tools.
   - Плюс tar `/opt/portainer/volumes/homeassistant` без `backups/` в `/opt/portainer/volumes/homeassistant-backup-20261211-pre-2026.12.2.tgz` (~2 GB, кілька хвилин; через одноразовий alpine-контейнер, бо папка root-owned).
   - Зроблено 2026-12-11 09:43: HA backup `pre-2026.12.2-20261211` (674 MB, з базою, `/config/backups/`) і `/opt/portainer/volumes/homeassistant-backup-20261211-pre-2026.12.2.tgz` (668 MB, gzip перевірено, без `backups/`).
3. Тег у Git: `portainer/homeassistant/docker-compose.yml` -> `2026.12.2`, коміт і пуш (твій дозвіл).
4. Portainer, стек homeassistant: Pull and redeploy (робиш ти). Простій: старт HA 1-3 хв, перший старт після міграцій бази може бути довшим.
5. Перевірка.
   - `docker logs homeassistant` перші 5 хв: ERROR, custom components, міграція recorder.
   - Settings -> About: 2026.12.2. Alert orjson у repairs зник.
   - Settings -> Marketplace відкривається, прийняти notice про ризики, 50 пакетів у Installed, update-сутності на місці; repairs про `/hacsfiles/` і рестарт.
   - Одразу оновити відкладені пакети з Marketplace, першим SmartIR 1.18.2 (без нього кондиціонери не працюють), потім ha-mcp, browser_mod, pirate-weather. Після цього рестарт.
   - Замінити `extra_module_url` на `/local/community/...` (через Forgejo-репо конфігу).
   - Custom components: всі 21 завантажились (`Settings -> Devices & services`, нема "not loaded").
   - ZHA, Hue, Alarmo, HomeKit bridges, EcoFlow, Protect: живі сутності.
   - Пройтись по дашбордах щодо змінених імен (Entity names, дочірні пристрої ZHA).
   - Uptime Kuma монітор homeassistant зелений, healthcheck healthy.
   - Зроблено 2026-12-11: тег 2026.12.2 у Git (bb23b91), redeploy о 09:51. HACS змігрував у Marketplace (запис `hacs` зник, `marketplace` один). Попередження Marketplace прийняв користувач. Оновлено SmartIR 1.18.2, ha-mcp 9.5.0, browser_mod 3.5.0, pirate-weather 1.9.5, Adaptive Lighting 1.35.1, рестарт о 09:57. Alert orjson зник, контейнер healthy, кондиціонери SmartIR, Battery Notes, Better Thermostat, EcoFlow, Plant, iCloud3 на місці (Battery Notes і Better Thermostat потребують ~1 хв після старту).
   - Лишилось: `extra_module_url` на `/local/community/...` (Forgejo-репо конфігу), 33 порожні старі записи Battery Notes, мажори better_thermostat 2.0.1 + UI-картка 3.4.0 і clock-weather-card 3.2.0. Попередження plant `other_flower_card` закрито 2026-12-11: Flower Card видалено з Marketplace, ресурс дашборда тепер `/plant/flower-card.js` з інтеграції Plant. Clock Weather Card видалено (дві її копії на вкладці weather були припарковані). Better Thermostat 2.0.1 і UI-картку 3.4.0 встановлено з Marketplace о 10:17; рестарт о 10:34, BT 2.0.1 працює (control_mode optimal, calibrator healthy на обох клапанах, targets, пресети й heating_power збереглись).
6. Відкат, якщо щось критичне: тег назад на `2026.9.2`, redeploy. Якщо зіпсувалась база або `.storage`, зупинити контейнер і розпакувати tar з кроку 2. Downgrade з тією ж базою після міграції схеми recorder ризикований, тому tar обов'язковий.
