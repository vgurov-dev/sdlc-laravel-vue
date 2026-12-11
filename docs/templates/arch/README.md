# Скелет `docs/arch/` продукта

Шаблоны архитектурной документации продукта (не эпика). При bootstrap / в эпике `architecture` скопируйте в `docs/arch/`:

```bash
mkdir -p docs/arch/adr
cp docs/templates/arch/{ARCHITECTURE_VISION.md,ADR.md,nfr-profile.md,threat-boundaries.md,data-dictionary.yaml} docs/arch/
cp docs/templates/arch/adr/ADR-0000-template.md docs/arch/adr/
```

| Файл | Что | Кто обновляет | Skill |
| --- | --- | --- | --- |
| `ARCHITECTURE_VISION.md` | обзор: контекст, компоненты, потоки данных, деплой | architecture-generator (после `approved`) | `architecture-decision-engine` |
| `ADR.md` + `adr/ADR-NNNN-*.md` | журнал решений (индекс + по файлу на решение) | architecture-generator, любой генератор при значимом решении | `architecture-decision-engine`, `requirements-architecture-management` |
| `nfr-profile.md` | NFR-профиль продукта: латентность, RPS 1/5/15, доступность, железо | architecture-generator | `architecture-nfr-profile`, rule `architecture-load-and-capacity.mdc` |
| `threat-boundaries.md` | границы доверия, классификация данных, классы угроз | architecture-generator | `architecture-threat-boundaries`, `application-security-gate` |
| `data-dictionary.yaml` | словарь концептов данных | **только** `validate-data-spec.py --mode merge` (release) | `data-spec-contract` |

Эпический `docs/modules/<module>/increments/<NNN>/brief.md` — рабочий документ эпика; в `docs/arch/` переносится только принятое (ссылкой на эпик и ADR).
