# Run LIGHT Health locally — 3 terminals

Run each command in its own PowerShell window. Keep all 3 open.

## 1. Backend (Terminal 1)

```powershell
cd d:\Lightco\light-health-backend; .\venv\Scripts\python.exe -m uvicorn app.main:app --port 3001
```

Wait until it prints `Uvicorn running on http://127.0.0.1:3001`.

## 2. Frontend (Terminal 2)

```powershell
cd d:\Lightco\light-health-backend\frontend; npm run start
```

Wait until it prints `Ready in ...` (serves on port 3000).

## 3. Public tunnel (Terminal 3) — STABLE URL

```powershell
C:\ngrok\ngrok.exe http --url=https://nonexpressively-supportable-leisha.ngrok-free.dev 3000
```

This always uses the SAME permanent URL:

**https://nonexpressively-supportable-leisha.ngrok-free.dev**

---

## Notes

- The ngrok static domain never changes — safe to share with the client.
- First visit shows an ngrok "Visit Site" warning page — click through once, then it works.
- Keep all 3 windows open and the PC awake while anyone is viewing it.
- Stop with Ctrl+C in each window.
- After changing code, rebuild the frontend first:
  `cd d:\Lightco\light-health-backend\frontend; npm run build`
