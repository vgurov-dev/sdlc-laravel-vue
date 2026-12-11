# Terraform в РФ: эфемерные VM для стендов (этап 4, скелет готов)

Сейчас стенды — изолированные Compose-копии на dev-сервере (Ansible). Terraform нужен позже и только для эфемерных VM в облаке с API, когда одного dev-сервера станет мало. Скелет: `infra/terraform/{main.tf,variables.tf,outputs.tf,.terraformrc.example}`.

## Почему Terraform, а не OpenTofu

- Реестр OpenTofu не содержит провайдеров Yandex Cloud и Cloud.ru (удалены из-за санкционных требований), а они нужны в первую очередь.
- Terraform CLI и провайдеры доступны из РФ через зеркала облаков. Решение: обычный Terraform, провайдеры через зеркало.

## Зеркала

| Что | Где |
| --- | --- |
| Провайдеры (Yandex, по умолчанию) | `https://terraform-mirror.yandexcloud.net/` — `network_mirror` в `~/.terraformrc` (`infra/terraform/.terraformrc.example`) |
| Бинарник Terraform | `https://hashicorp-releases.yandexcloud.net/terraform/` |
| VK Cloud | своё зеркало провайдеров и провайдер `vk-cs/vkcs`; URL — из документации VK Cloud (раздел Terraform) |
| Cloud.ru | провайдер Cloud.ru Evolution из собственного реестра Cloud.ru; адрес — в документации Cloud.ru |

На раннере: `TF_CLI_CONFIG_FILE=/etc/terraform/terraformrc` с блоком из примера. State — в Object Storage (backend `s3`, `terraform init -backend-config=backend.hcl`), блокировки — через YDB/DynamoDB-совместимую таблицу или `-lock=false` только для одноразовых стендов.

## Почасовая оплата: прикидка

Пример для Yandex Cloud, VM 2 vCPU (50 %) / 4 ГБ / 20 ГБ SSD, прерываемая. Цены меняются — сверяйте с калькулятором облака перед включением.

| Параметр | Значение |
| --- | --- |
| Время жизни стенда на PR | ~20–40 мин (деплой + k6/Playwright/Lighthouse/ZAP) |
| PR-прогонов в месяц | 150 |
| Часы VM в месяц | 150 × 0,5 ч ≈ 75 ч |
| Формула | `часы × (ставка vCPU × ядра × доля + ставка RAM × ГБ) + диск × часы` |

Вывод: при десятках-сотнях прогонов в месяц эфемерные VM стоят единицы сотен рублей; главный риск — **забытые** VM (720 ч/мес вместо 0,5 ч). Поэтому два слоя защиты ниже обязательны.

## Обязательный lifecycle

1. `terraform apply` в job `create` (метки `purpose=ephemeral-stand`, `stand_id`, `expires_at`).
2. Тесты против VM (те же reusable-workflows, `STAND_URL` = IP/DNS VM).
3. `terraform destroy` в отдельном job с `if: always()` — выполняется даже при падении или отмене тестов.
4. Ночной TTL-cleanup (как `stand-ttl-cleanup.yml`): удаляет всё с `purpose=ephemeral-stand` и `expires_at` < now через CLI облака (`yc compute instance list --format json` → фильтр по меткам → delete).
5. Сервисный аккаунт имеет права только на выделенную папку стендов; в ней нет ничего, кроме стендов. Прод в другой папке/облаке и этому аккаунту недоступен.

## Чего не делать

- Не использовать OpenTofu для Yandex/Cloud.ru.
- Не хранить ключи сервисного аккаунта в репозитории: только секрет окружения `stand` или файл на раннере.
- Не запускать Terraform-джобы из PR форков (см. `self-hosted-runner.md`).
