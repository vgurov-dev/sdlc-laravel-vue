# Data spec — требование → данные → контракт → БД → копии → тесты

**Статус:** Stage 1. **Skill:** `.cursor/skills/data-spec-contract/SKILL.md`. **Валидатор:** `scripts/ci/validate-data-spec.py`.

## 1. Зачем

Одно бизнес-значение («сумма заказа») живёт в колонке, в поле API, в индексе поиска, в подписи на экране. Если у значения нет одного владельца, оно расходится: две колонки «total», индекс отстаёт после импорта, подпись захардкожена в Vue. Data spec фиксирует для каждого значения цепочку и делает её проверяемой кодом, а не ревьюером.

## 2. Артефакты

| Артефакт | Кто пишет | Кто проверяет |
| --- | --- | --- |
| `docs/modules/<module>/data-spec.yaml` | contracts-generator | contracts-auditor (`--mode plan`), backend-auditor и qa (`--mode impl`) |
| `docs/arch/data-dictionary.yaml` | release (`--mode merge`) | CI (`--mode merge --check`) |
| шаблон `docs/templates/module/data-spec.yaml` | kit | — |
| схема `docs/process/schemas/data-spec.schema.json` | kit | `test_validate_data_spec.py` сверяет ключи схемы и валидатора |

## 3. Модель

- **Концепт** `DC-<ENTITY>-<ATTR>` — одно бизнес-значение, ID стабилен между модулями (ключ словаря).
- **Владелец** ровно один: `column` (`table.column`, тип, ограничения) | `derived` (`derived_from` + `formula` + `behavior_test`) | `external` (`source`).
- **Контракт** — файл в `contracts/` модуля и имя поля.
- **Читатели** — файлы кода, которые читают поле (Resource, DTO, Filament, Vue).
- **Копии** — денормализация (индекс поиска, кэш, витрина): `store`, `ref`, `sync`, `parity_test`; для вычисляемых владельцев `refresh_required: true`.
- **Тесты** — имена/ID тестов; режим impl ищет их в коде тестов (`tests/`, `src/tests/`).
- `fr[]` — ID требований из `spec.yaml` модуля; `non_data_fr` — требования без данных, с причиной; `non_data_columns` — служебные колонки, с причиной.

## 4. Где в пайплайне

| Стадия | Режим | Гейт |
| --- | --- | --- |
| contracts | `plan` | contracts-auditor не ставит `approved` без зелёного `--mode plan`; hard gate `before: backend requires contracts-auditor` (lanes fast/standard/critical) |
| backend | `impl` | backend-auditor: колонки, читатели, литералы, обратная проверка новых колонок (`--base`) |
| qa | `impl` | qa-auditor: тесты из спеки существуют и зелёные, parity-тесты копий в прогоне |
| release | `merge` | словарь `docs/arch/data-dictionary.yaml` обновлён и закоммичен |

Модуль без данных (чисто UI/документация) data-spec не пишет; отсутствие файла валидатор пропускает.

## 5. Правила валидатора

| Код | Режим | Правило |
| --- | --- | --- |
| DS1 | все | форма по схеме: версия, `module`, `DC-*`, `owner.kind`, неизвестные ключи |
| DS2 | все | каждое требование `spec.yaml` — в концепте или `non_data_fr`; нет ссылок на несуществующие ID |
| DS3 | все | один `table.column` — один концепт; derived со ссылками на существующие концепты; external с source |
| DS4 | все | копия: store/ref/sync/parity_test; refresh_required для derived/generated |
| DS5 | все | у концепта есть tests/behavior_test; derived — с behavior_test (impl: тесты найдены в коде) |
| DS6 | все | файл контракта существует и упоминает поле |
| DI1 | impl | колонка владельца есть в миграциях (`src/database/migrations`) или в `--schema-json` |
| DI2 | impl | читатели существуют и упоминают поле |
| DI3 | impl | `forbid_literals` не встречаются в `src/` вне `allow_in` |
| DI4 | impl + `--base` | новые колонки из миграций диффа принадлежат концептам или `non_data_columns` |
| DI5 | impl | тесты есть в матрице или в коде тестов |
| DM1 | merge | тот же DC-ID из другого модула с другим владельцем — конфликт (нужен `supersedes`) |
| DM2 | merge | один `table.column` — один владелец во всём словаре |

Команды:

```bash
python3 scripts/ci/validate-data-spec.py --module <module> --mode plan
python3 scripts/ci/validate-data-spec.py --module <module> --mode impl --base origin/dev [--schema-json cols.json]
python3 scripts/ci/validate-data-spec.py --module <module> --mode merge [--check]
python3 scripts/ci/validate-data-spec.py --from-diff origin/dev --mode plan   # CI
```

`--schema-json` — выгрузка со стенда:

```bash
docker compose exec -T db psql -U app -d app -Atc \
  "select json_agg(json_build_object('table_name',table_name,'column_name',column_name)) \
   from information_schema.columns where table_schema='public'" > cols.json
```

## 6. Опционально: шаблон теста паритета PG ↔ поисковый индекс

Не обязателен; нужен только модулам, где у концепта есть копия `store: search-index`. Тест-ID из `copies[].parity_test`.

```php
<?php
// tests/Feature/Search/OrderIndexParityTest.php
/** @group IT-ORD-02 */
final class OrderIndexParityTest extends TestCase
{
    use RefreshDatabase;

    public function test_index_matches_owner_column(): void
    {
        $orders = Order::factory()->count(25)->create();
        $this->artisan('scout:import', ['model' => Order::class])->assertOk();   // или ваш sync-путь (event/job)

        foreach ($orders as $order) {
            $doc = $this->searchDocument('orders', $order->getKey());          // хелпер к вашему движку
            $this->assertNotNull($doc, "нет документа для заказа {$order->getKey()}");
            $this->assertSame((string) $order->total_amount, (string) $doc['total']);
        }
    }

    public function test_index_refreshes_after_owner_change(): void           // для refresh_required: true
    {
        $order = Order::factory()->create(['total_amount' => '10.00']);
        $order->update(['total_amount' => '12.50']);
        $this->drainQueue();                                                   // sync: job/event
        $this->assertSame('12.50', (string) $this->searchDocument('orders', $order->getKey())['total']);
    }
}
```

Правила шаблона: выборка ≥ 20 строк из фабрики, сравнение по строковому представлению (без float-погрешностей), отдельный тест на обновление для `refresh_required`. Для Postgres full-text без внешнего движка (`tsvector`-колонка) копия — `store: table`, `sync: trigger`, parity-тест сравнивает `to_tsvector(...)` с колонкой.

## 7. Словарь `docs/arch/data-dictionary.yaml`

Собирается только `--mode merge`; руками не правится. Концепт хранит `owner`, `copies` (без тестов), `contract_fields`, `modules`. Новое значение того же концепта в другом модуле (другой владелец) — новый ID с `supersedes: <старый>`; старый удаляется из словаря при слиянии.
