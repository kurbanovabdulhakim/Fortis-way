---
title: CargoFlow (MoveWise) CRM Architecture & Operating Manual
description: Complete architectural breakdown, field mapping, and autonomous agent protocol for MoveWise CRM (CargoFlow)
status: active
category: architecture
tags: [crm, cargoflow, movewise, api, automation, logistics]
last-verified: 2026-11-26
summary-ru: Полный архитектурный справочник, карта функций и регламент автономной работы ИИ-агента в CRM MoveWise (CargoFlow)
summary-uz: MoveWise (CargoFlow) CRM tizimining to'liq arxitekturasi, funksiyalar xaritasi va AI agentning avtonom ishlash qo'llanmasi
related:
  - AGENTS.md
  - db/schema.md
  - docs/superpowers/plans/2026-11-26-movewise-crm-automation.md
---

# CargoFlow (MoveWise) CRM: Архитектурный справочник и регламент работы ИИ-агента

> **URL системы:** [https://app.movewise.ru/requests](https://app.movewise.ru/requests)  
> **Рабочее пространство:** `CargoFlow | FortisWay`  
> **Основной пользователь:** Курбанов Абдулхаким (`Логист` / 1-й логист)  
> **Платформа:** React 18 SPA (Vite, TailwindCSS, Redux Toolkit Query), REST API `/api/v1`

---

## 1. Общая структура CRM-системы

CRM-система MoveWise (CargoFlow) разделена на 3 ключевых контура:

```mermaid
graph TD
    subgraph Operations ["1. РАБОЧЕЕ ПРОСТРАНСТВО (Операционный контур)"]
        Dashboard["Дашборд /"]
        Requests["Заявки на перевозку /requests"]
        Kanban["Канбан-доска /board"]
        Tasks["Задачи /tasks"]
        Chat["Чат /chat"]
        Documents["Документы /documents"]
        Reports["Отчеты /reports"]
    end

    subgraph Directories ["2. СПРАВОЧНИКИ (Мастер-данные)"]
        Clients["Клиенты /clients"]
        Carriers["Перевозчики /carriers"]
        Vehicles["Машины (Тягачи) /vehicles"]
        Trailers["Прицепы /trailers"]
        Drivers["Водители /drivers"]
        CargoTypes["Типы грузов /cargo-types"]
        Dictionary["Классификаторы /dictionary"]
    end

    subgraph Settings ["3. НАСТРОЙКИ АККАУНТА (Администрирование)"]
        Funnels["Воронки и этапы /funnels"]
        DocTemplates["Шаблоны документов /doc-templates"]
        CustomFields["Пользовательские поля /fields"]
        Users["Сотрудники и роли /users"]
        OrgStructure["Оргструктура /org-structure"]
        Audit["История и аудит /audit"]
    end

    Operations --> Directories
    Settings --> Operations
```

---

## 2. Разбор разделов и их назначение

### Блок 1: Рабочее пространство (Оперативный контур)

1. **Заявки на перевозку (`/requests`):**
   * **Главный рабочий экран логиста.** Табличный реестр всех перевозок компании.
   * **Ключевые функции:**
     * `+ Новая заявка`: создание черновика рейса (`POST /api/v1/requests`).
     * Быстрые фильтры по этапам воронки (Новая, В пути, Выгружен и т.д.).
     * Фильтрация по периоду дат, ответственному логисту, клиенту.
     * Поиск по номеру заявки (`CF-2026-XXXX`), клиенту или маршруту.
     * Экспорт реестра в Excel.
2. **Канбан (`/board`):**
   * Интерактивная доска со столбцами этапов воронки.
   * Служит для визуального контроля: карточки заявок перемещаются между этапами (drag-and-drop или через API `/api/v1/requests/{id}/move`).
3. **Дашборд (`/`):**
   * Сводные финансовые и операционные метрики: количество активных рейсов, общий оборот, маржинальность компании за месяц, статистика по логистам.
4. **Задачи (`/tasks`):**
   * Задачник с дедлайнами по рейсам: звонки клиентам, запрос оригиналов документов у водителей, контроль оплат. Задачи могут привязываться напрямую к заявкам (`/api/v1/requests/{id}/tasks`).
5. **Чат (`/chat`):**
   * Внутренний мессенджер: переписка между логистами и обсуждение конкретных рейсов в привязке к ID заявки.
6. **Документы (`/documents`):**
   * Реестр сгенерированных и прикрепленных файлов: договоры-заявки, счета на оплату, акты выполненных работ, доверенности.
7. **Отчеты (`/reports`):**
   * Финансовые и управленческие срезы: выручка, маржа, статистика по клиентам и перевозчикам, экспорт в 1С.

---

### Блок 2: Справочники (Мастер-данные)

| Раздел | URL | Назначение для ИИ-агента | API эндпоинт |
|---|---|---|---|
| **Клиенты** | `/clients` | Заказчики грузоперевозок. Хранят ИНН, контакты, договоры, историю оплат и доставок. | `GET / POST /api/v1/directories/clients` |
| **Перевозчики** | `/carriers` | Транспортные компании и владельцы автопарков. Оценка надежности, контакты диспетчеров, форма оплаты. | `GET / POST /api/v1/directories/carriers` |
| **Машины** | `/vehicles` | База тягачей: госномера, марки, грузоподъемность, GPS-трекеры. | `GET / POST /api/v1/directories/vehicles` |
| **Прицепы** | `/trailers` | База полуприцепов: тенты (92–105 м³), рефрижераторы, меги, зерновозы, изотермы. | `GET / POST /api/v1/directories/trailers` |
| **Водители** | `/drivers` | ФИО, паспорта, водительские удостоверения, телефоны, наличие шенгенских виз / TIR. | `GET / POST /api/v1/directories/drivers` |
| **Типы грузов** | `/cargo-types` | Классификатор (Текстиль, Зерно, Оборудование, Кабель, Химия без ADR, Продукты). | `GET / POST /api/v1/directories/cargo-types` |
| **Классификаторы** | `/dictionary` | Дополнительные системные списки (валюты: USD, UZS, EUR; условия Incoterms: EXW, FCA, CPT). | `GET /api/v1/directories/dictionary` |

---

### Блок 3: Настройки аккаунта (Конфигурация)

* **Воронки и этапы (`/funnels`):** Структура движения заказа от лида до закрытия.
* **Шаблоны документов (`/doc-templates`):** Шаблоны с автоподстановкой тегов (`{{client_name}}`, `{{route}}`, `{{price}}`, `{{driver_name}}`).
* **Пользовательские поля (`/fields`):** Кастомные свойства заявок.
* **Сотрудники и роли (`/users`):** Учетные записи. Абдулхаким Курбанов закреплен с ролью «Логист».

---

## 3. Воронка продаж и этапы движения заявки

Каждая перевозка в MoveWise проходит 10 строго регламентированных этапов:

```mermaid
stateDiagram-v2
    [*] --> Новая: Поступление лида / Создание заявки
    Новая --> В_пути: Погрузка завершена, водитель выехал
    В_пути --> Выгружен: Доставка на склад грузополучателя
    Выгружен --> Ожидаем_документы: Водитель отправляет фото CMR / ТТН
    Ожидаем_документы --> Передано_в_1С: Бухгалтерия проводит проводки
    Передано_в_1С --> Оригиналы_отправлены: Документы высланы клиенту
    Оригиналы_отправлены --> Ждём_оплату: Ожидание оплаты по договору
    Ждём_оплату --> Закрыта: Оплата получена, маржа зафиксирована
    Закрыта --> [*]

    Новая --> Отменена_заказчиком: Клиент передумал / срыв
    Новая --> Отменена_исполнителем: Нет подходящего автопарка
```

---

## 4. Спецификация API и Модель данных

### Аутентификация
* **Base URL:** `https://app.movewise.ru/api/v1`
* **Авторизационный заголовок:** `Authorization: Bearer <token>`
* **Хранилище токена в браузере:** `localStorage.getItem("cargoflow_token")`
* **Сессия пользователя:** `localStorage.getItem("cargoflow_auth")`

### Модель заявки (Поля `Request`)
```json
{
  "id": 101,
  "number": "CF-2026-0002",
  "title": "Ташкент — Борхен (Германия) / Бытовая химия",
  "stage_id": 1,
  "client_id": 45,
  "carrier_id": 12,
  "responsible_id": 1,
  "second_logistician_id": null,
  "direction": "Ташкент (Узбекистан) — Борхен (Германия)",
  "cargo": "Бытовая химия, 30 паллет, 22 т",
  "vehicle_type": "Тент 96-105 м3 (непромокаемый)",
  "client_amount": 8000.0,
  "client_currency": "USD",
  "carrier_amount": 7200.0,
  "carrier_currency": "USD",
  "margin": 800.0,
  "priority": "normal",
  "is_draft": false,
  "planned_start_at": "2026-11-28",
  "planned_end_at": "2026-12-14",
  "notes": "Оплата 50% аванс, остаток по выгрузке"
}
```

---

## 5. Протокол автономного добавления лида агентом

Когда пользователь присылает лид или заявку в чат/Telegram, агент выполняет следующий 5-шаговый протокол без участия человека:

```mermaid
sequenceDiagram
    autonumber
    actor User as Курбанов Абдулхаким
    participant Agent as ИИ-Агент (Antigravity)
    participant DB as Локальная БД (fortisway.db)
    participant CRM as CargoFlow API (app.movewise.ru)
    participant TG as Telegram Bot (@hermes_0078bot)

    User->>Agent: "Вот лид: Ташкент - Германия, текстиль 22т, $8000"
    Note over Agent: 1. Извлечение параметров (маршрут, груз, ставка, даты)
    Agent->>DB: 2. Проверка и фиксация в tariffs_routes / clients
    Agent->>CRM: 3. POST /api/v1/requests (создание заявки от имени Курбанова А.)
    CRM-->>Agent: { id: 102, number: "CF-2026-0002" }
    Agent->>CRM: 4. PUT /api/v1/requests/102/route (заполнение маршрута)
    Agent->>CRM: 5. PATCH /api/v1/requests/102 (привязка клиента, ставки $8000, груза)
    Agent->>TG: 6. Отчет со ссылкой: "Заявка CF-2026-0002 создана в CRM"
    Agent-->>User: "Заявка успешно внесена в CargoFlow, номер CF-2026-0002"
```

### Формат данных для создания лида в 1 клик:
1. **Маршрут:** Пункт погрузки (город, страна) ➔ Пункт выгрузки (город, страна).
2. **Груз:** Наименование, вес (т), объем (м³), температурный режим / требования к кузову.
3. **Ставка заказчика:** Сумма и валюта (`client_amount`, `client_currency`).
4. **Ставка перевозчика:** Проходная сумма (`carrier_amount`), расчет плановой маржи (стандартная средняя наценка FortisWay — **+300 $**, если не указана иная: `client_amount = carrier_amount + 300`).
5. **Даты:** Планируемая дата заезда на погрузку (`planned_start_at`).
6. **Ответственный:** Автоматически выставляется Курбанов Абдулхаким (`responsible`).
