# Port Configuration

## Reserved Ports (DO NOT USE)

The following port ranges are reserved for other applications on this system:

| Range | Reason |
|-------|--------|
| 3000-3010 | Reserved - conflicts with other apps |
| 8000-8010 | Reserved - conflicts with other apps |

## Allowed Ports for This Project

| Service | Port Range | Default Port |
|---------|------------|--------------|
| **Frontend (React)** | 3020-3029 | 3020 |
| **Backend (FastAPI)** | 8020-8029 | 8020 |

## Configuration

### Frontend (Vite/React)
```json
// vite.config.ts
export default defineConfig({
  server: {
    port: 3020
  }
})
```

### Backend (FastAPI)
```python
# Run with:
uvicorn main:app --host 0.0.0.0 --port 8020
```

## Conflict Resolution

If a port is already in use:
1. Increment by 1 within the allowed range
2. Example: If 3020 is busy, try 3021, then 3022, etc.
3. Stay within the 3020-3029 (frontend) or 8020-8029 (backend) ranges

---
*Last updated: 2024-12-12*

