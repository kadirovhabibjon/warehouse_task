# Omborxona tizimi — Mock Task

Django + Django Rest Framework + SQLite asosidagi REST API. API mahsulotlar soniga qarab kerakli xomashyoni hisoblaydi, ombordagi partiyalardan FIFO tartibida (warehouse `id` bo‘yicha) ajratadi va yetishmagan qismini `warehouse_id: null`, `price: null` bilan qaytaradi.

## Muhim biznes qoidasi

Hisoblash vaqtida `warehouses.remainder` **bazada o‘zgarmaydi**. Bitta request ichida esa oldingi mahsulot ishlatgan virtual qoldiq keyingi mahsulot uchun qayta ishlatilmaydi.

## Texnologiyalar

- Python
- Django
- Django Rest Framework
- SQLite3
- drf-spectacular / Swagger UI
- Postman collection

## Ishga tushirish

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

Repo bilan birga `db.sqlite3` ham tayyor holatda berilgan. Shuning uchun dependencylar o‘rnatilgach, to‘g‘ridan-to‘g‘ri `python manage.py runserver` bilan ham ishga tushirish mumkin. `migrate` va `seed_data` komandalarini yuqoridagi tartibda ishlatish database’ni qayta tiklash uchun berilgan.

## Endpointlar

- `POST /api/warehouse/calculate/` — asosiy hisoblash API
- `GET /api/health/` — health check
- `GET /api/docs/` — Swagger UI
- `GET /api/schema/` — OpenAPI schema

### Taskdagi asosiy request

```json
[
  {"product_code": 238923, "quantity": 30},
  {"product_code": 498723, "quantity": 20}
]
```

### Expected response

```json
{
  "result": [
    {
      "product_name": "Koylak",
      "product_qty": 30,
      "product_materials": [
        {"warehouse_id": 1, "material_name": "Mato", "qty": 12, "price": 1500},
        {"warehouse_id": 2, "material_name": "Mato", "qty": 12, "price": 1600},
        {"warehouse_id": 5, "material_name": "Tugma", "qty": 150, "price": 300},
        {"warehouse_id": 3, "material_name": "Ip", "qty": 40, "price": 500},
        {"warehouse_id": 4, "material_name": "Ip", "qty": 260, "price": 550}
      ]
    },
    {
      "product_name": "Shim",
      "product_qty": 20,
      "product_materials": [
        {"warehouse_id": 2, "material_name": "Mato", "qty": 28, "price": 1600},
        {"warehouse_id": 4, "material_name": "Ip", "qty": 40, "price": 550},
        {"warehouse_id": null, "material_name": "Ip", "qty": 260, "price": null},
        {"warehouse_id": 6, "material_name": "Zamok", "qty": 20, "price": 2000}
      ]
    }
  ]
}
```

## Seed data

### Product

| id | product_name | product_code |
|---:|---|---:|
| 1 | Koylak | 238923 |
| 2 | Shim | 498723 |

### Material

| id | material_name |
|---:|---|
| 1 | Mato |
| 2 | Tugma |
| 3 | Ip |
| 4 | Zamok |

### ProductMaterial

| id | product | material | quantity / 1 product |
|---:|---|---|---:|
| 1 | Koylak | Mato | 0.8 |
| 2 | Koylak | Tugma | 5 |
| 3 | Koylak | Ip | 10 |
| 4 | Shim | Mato | 1.4 |
| 5 | Shim | Ip | 15 |
| 6 | Shim | Zamok | 1 |

> Task matnida shim uchun `10 m ip` deb yozilgan, ammo taskning o‘zidagi tekshiruv qiymati va expected response 20 ta shim uchun `300 m ip` (`40 + 260`) talab qiladi. Shu sabab expected response’ni aynan olish uchun seed qiymati `15 m / dona` qilib qo‘yilgan.

### Warehouse

| id | material | remainder | price |
|---:|---|---:|---:|
| 1 | Mato | 12 | 1500 |
| 2 | Mato | 40 | 1600 |
| 3 | Ip | 40 | 500 |
| 4 | Ip | 300 | 550 |
| 5 | Tugma | 150 | 300 |
| 6 | Zamok | 20 | 2000 |

## Test

Dependencylar o‘rnatilgach:

```bash
python manage.py test
```

Core allocation algoritmi Django’dan mustaqil ham testlanadi:

```bash
python -m unittest tests.test_allocation_service -v
```

## Postman

`postman/Warehouse_Mock_Task.postman_collection.json` faylini Postman’ga import qiling. `base_url` default qiymati `http://127.0.0.1:8000`.
