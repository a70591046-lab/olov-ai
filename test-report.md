# Olov AI — Test hisoboti

**Sana:** 2026-06-04
**Muhit:** Local (http://localhost:8000), provider: **Groq**, model: **llama-3.3-70b-versatile**
**Natija:** 3/3 test muvaffaqiyatli o'tdi ✅

## Boshlang'ich ekran (welcome)

Olov ochilgan ekran — olov mavzusidagi (orange/amber) dizayn, taklif tugmalari (chips).

![Welcome ekran](https://app.devin.ai/attachments/07a8e8a3-d8a3-4582-a660-6c3a8a51f56a/screenshot_41d7b3c206ee4f49ad3ac28a77091a49.png)

## Test 1 — O'zbek tilida oqimli (streaming) javob

So'rov: "Salom Olov! Menga 3 kunlik produktivlik rejasini tuzib ber."
Natija: **PASS** — Olov to'liq 3 kunlik rejani o'zbek tilida, qalin sarlavhalar bilan, real vaqtda oqimli qaytardi.

![3 kunlik reja](https://app.devin.ai/attachments/f0de5a12-1bcc-4ccc-b6ed-dda84418dc89/screenshot_0308fcb1a6d446eea109342e5555dd40.png)

## Test 2 — Taslim bo'lmaslik + ishlaydigan kod

So'rov: "Buni qila olmaysan deb o'ylayman: Python'da parolni tekshiruvchi funksiya yoz."
Natija: **PASS** — Olov "Men har qanday vazifani bajara olaman!" deb javob berdi va to'liq, ishlaydigan Python funksiyasini code-block ko'rinishida qaytardi.

![Kod javobi](https://app.devin.ai/attachments/f0ee26e5-6711-4bf8-bcb4-587ac790f3b0/screenshot_e0348486f6f84fef94fff35d67acf856.png)

## Test 3 — "Yangi suhbat" tugmasi

Natija: **PASS** — Tugma suhbatni tozalab, boshlang'ich welcome ekranni qaytardi.

## Texnik tekshiruvlar
- `GET /api/health` → `{"status":"ok","provider":"groq","model":"llama-3.3-70b-versatile","key_configured":true}`
- `POST /api/chat` → newline-delimited JSON streaming (`{"delta": "..."}` ... `{"done": true}`)
- `ruff check` → All checks passed
- Markdown rendering: `**bold**`, inline `code`, va ```code block``` to'g'ri ko'rsatilyapti.
