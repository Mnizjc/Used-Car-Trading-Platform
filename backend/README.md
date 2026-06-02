# Car Trading Backend (Django)

## Requirements
- Python 3.10+

## Install
```bash
pip install -r requirements.txt
```

## Run (dev)
```bash
cd backend
python manage.py makemigrations
python manage.py migrate
python manage.py runserver 8000
```

## API base
`http://127.0.0.1:8000/api`

## Auth (session)
The frontend should send cookies: `axios` with `withCredentials: true`.

Endpoints:
- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/logout`
- `GET  /api/me`

## Core transaction flow (your rules)
1. User: `POST /api/transactions` (status `REQUESTED`)
2. User: `POST /api/transactions/{id}/cancel` (only in `REQUESTED`)
3. Merchant: `POST /api/transactions/{id}/accept` (deduct quota; status `PENDING_PAYMENT`; contract generated)
4. Merchant: `POST /api/transactions/{id}/reject` (only in `REQUESTED`)
5. User: `POST /api/transactions/{id}/pay` (mock pay; status `PENDING_DELIVERY`)
6. Merchant: `POST /api/transactions/{id}/confirm-delivery` (status `COMPLETED`)

## Minimal data to run (you need vehicles + promotions)
- Merchant publishes vehicle:
  - `POST /api/vehicles/create`
  - body: `title, price, tradeQuotaTotal (optional), vehicleTags (optional list)`
- Admin approves vehicle (makes it visible):
  - `POST /api/admin/vehicles/{id}/approve`
- Admin creates promotion (optional, for discounts):
  - `POST /api/admin/promotions`
  - body: `name, discountType, discountValue, priority(optional), requiredVehicleTag(optional)`

## Dev: trigger auto-cancel (12h timeout)
Since Celery/定时任务未引入，为了你联调方便，提供一个管理员手动触发接口：
- `POST /api/dev/transactions/cancel-expired`
  - 仅允许 `ADMIN` 角色
  - 会取消 `REQUESTED` 且已过 `expires_at` 的交易

## Dev: seed demo data
To quickly see the site without manual setup:
- `python manage.py seed_demo --force`
It creates:
  - `admin/admin123` (ADMIN)
  - `merchant/merchant123` (MERCHANT)
  - `buyer/buyer123` (USER)
  - one approved vehicle + one active promotion
