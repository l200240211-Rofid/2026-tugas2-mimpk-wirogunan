# Frontend MIM PK Wirogunan

SPA React untuk halaman publik dan CMS. Gunakan Node.js 24 serta npm untuk mencocokkan image build Docker.

```powershell
npm ci
npm run dev
npm run lint
npm run build
```

Salin `.env.example` ke `.env` hanya untuk Vite lokal. Dengan Vite pada port 5173, jalankan Django pada port 8000 dan masukkan origin Vite ke allowlist CORS pengembangan pada Django.

| Variabel build | Fungsi |
| --- | --- |
| `VITE_API_URL` | Base URL API. Vite lokal memakai `http://127.0.0.1:8000/api`. Build Docker memakai `/api` di origin yang sama. |
| `VITE_DJANGO_ADMIN_URL` | Tautan Django Admin. Build Docker memakai `/admin/`. |
| `VITE_KONTAK_WA_MADRASAH` | Nomor WhatsApp publik opsional dalam format internasional Indonesia, tanpa tanda tambah. |

Variabel berawalan `VITE_` dapat terlihat oleh browser. Simpan secret Django, kredensial PostgreSQL dan SMTP hanya di lingkungan backend. Build menghasilkan `dist/`. Nginx melayani SPA, meneruskan `/api/` dan `/admin/`, dan membaca media publik dari volume Django.

Untuk pengujian gabungan, gunakan `http://localhost:3000` pada Compose lokal. Untuk panduan domain, HTTPS, dan pemulihan, lihat [panduan backend](../backend/README.md).
