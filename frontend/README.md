# Car Trading Frontend (Vue3 + Vite)

## Install
```bash
npm install
```

## Run
```bash
npm run dev
```

Frontend dev server runs at `http://localhost:5173`.
API requests are proxied to backend `http://localhost:8000` under `/api`.

## Session auth
Backend uses cookie-based session auth. Axios is configured with `withCredentials: true`.
Make sure your browser allows cookies for `localhost`.

## Main pages
- `/login`
- `/` 车辆列表 + 收藏 + 发起交易
- `/transactions/:id` 交易时间线 + 人性化按钮

