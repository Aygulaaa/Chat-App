<div align="center">

<img src="docs/hero.jpg" alt="Teleflow — real-time chat with free sticker packs" width="100%">

# Teleflow

**Real-time messaging that feels like a native iPhone app — now with free sticker packs.**

[![Download APK](https://img.shields.io/badge/Download-Android%20APK-f29383?style=for-the-badge&logo=android&logoColor=white)](https://github.com/Aygulaaa/Chat-App/releases/latest)
&nbsp;
[![Version](https://img.shields.io/github/v/release/Aygulaaa/Chat-App?style=for-the-badge&color=6d5bd0&label=version)](https://github.com/Aygulaaa/Chat-App/releases)

![Flutter](https://img.shields.io/badge/Flutter-02569B?style=flat-square&logo=flutter&logoColor=white)
![Dart](https://img.shields.io/badge/Dart-0175C2?style=flat-square&logo=dart&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-339933?style=flat-square&logo=nodedotjs&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white)
![Socket.io](https://img.shields.io/badge/Socket.io-010101?style=flat-square&logo=socketdotio&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Firebase](https://img.shields.io/badge/FCM-FFCA28?style=flat-square&logo=firebase&logoColor=black)

</div>

---

## 👀 At a glance

> A full-stack messenger I designed and built end to end: the **Flutter mobile app**, the **Node.js + Socket.io server**, the **PostgreSQL schema** and the **release pipeline**.

| | |
| --- | --- |
| 📱 **Platforms** | Android (APK in [Releases](https://github.com/Aygulaaa/Chat-App/releases/latest)), iOS |
| 🧱 **Architecture** | Clean Architecture (data → domain → presentation), feature-first folders, Riverpod |
| ⚡ **Real-time** | Socket.io for messages, typing, presence, receipts and reactions |
| 🧪 **Quality** | 13 unit & widget test suites, screenshot tests running the real UI |
| 📏 **Size** | ~23k lines of Dart · ~4.5k lines of TypeScript |

### How it fits together

```mermaid
flowchart LR
    A["📱 Flutter app<br/>Riverpod · Hive cache"] -- "REST (HTTPS)" --> B["🟢 Node.js + Express"]
    A <-- "WebSocket (Socket.io)" --> B
    B --> C[("🐘 PostgreSQL<br/>Supabase")]
    B --> D["☁️ Cloudinary<br/>photos · video · voice"]
    B --> E["🔔 Firebase FCM<br/>push notifications"]
    E -.-> A
```

---

## 🎉 New in v1.1 — Stickers!

Say it without typing. Tap the 🙂 in the message bar and pick from **26 free stickers in three hand-drawn packs**. They're bundled with the app, so they appear instantly, even on a slow connection.

<div align="center">
<img src="docs/stickers/showcase.png" alt="The three free sticker packs: Mochi & Bao, Pip the Penguin, Blobs" width="100%">
</div>

| Pack | Vibe |
| --- | --- |
| 🐰🐻 **Mochi & Bao** | A soft bunny and a chubby bear for hugs, giggles, naps and "good night" |
| 🐧 **Pip the Penguin** | Bold, die-cut, Telegram-style stickers with big expressions |
| 😎 **Blobs** | Glossy emoji faces for when a regular emoji just isn't loud enough |

Stickers work like any other message: reply to them, react to them and see read receipts. Your **recently used** stickers stay one tap away.

---

## 📱 Screenshots

<div align="center">

| Chats | Conversation | Sticker picker | Pick a pack |
| :---: | :---: | :---: | :---: |
| <img src="docs/screenshots/chats.jpg" width="200"> | <img src="docs/screenshots/conversation.jpg" width="200"> | <img src="docs/screenshots/sticker_picker.jpg" width="200"> | <img src="docs/screenshots/sticker_pack_pip.jpg" width="200"> |
| **Group chats** | **Light theme** | **Profile** | **Themes** |
| <img src="docs/screenshots/group.jpg" width="200"> | <img src="docs/screenshots/light.jpg" width="200"> | <img src="docs/screenshots/profile.jpg" width="200"> | <img src="docs/screenshots/appearance.jpg" width="200"> |

</div>

---

## ✨ Why you'll like it

<table>
<tr>
<td width="50%" valign="top">

### ⚡ Instant, everywhere
Messages, typing indicators, online status and reactions arrive **live over WebSockets**, with no pull-to-refresh.

### ✓✓ Receipts done right
Sent → delivered → **read**, tracked per person. In groups you can open **Message Info** to see exactly who has read your message.

### 💬 Talk your way
Text, **photos, videos, voice notes, files**, **stickers**, swipe-to-reply quotes and emoji reactions.

</td>
<td width="50%" valign="top">

### 🔒 Private by default
Hide your last seen or read receipts. **Block** someone and their messages stay hidden, Telegram-style. Add an **app lock** passcode on top.

### 🛡️ You control your sessions
See every device that's signed in, sign out one remotely or **terminate all other sessions** with one tap. Repeated failed logins trigger a temporary lockout.

### 🎨 Looks native
A restrained iOS-style glass design with **Midnight, Violet, Burgundy and Light** themes. It also works offline-first, thanks to a local cache.

</td>
</tr>
</table>

---

## 📥 Install

1. Grab **`Teleflow-v1.1.0.apk`** from the [latest release](https://github.com/Aygulaaa/Chat-App/releases/latest).
2. Open it on your Android phone. If asked, allow installs from your browser or file manager.
3. Already have v1.0? It **updates in place**, and your login stays.

> [!NOTE]
> Teleflow is in active development. The backend runs on a free Render instance, so the **first request after a quiet period can take ~30 seconds** while the server wakes up.

---

## 🛠️ Tech stack

| | Frontend (`frontend/`) | Backend (`backend/`) |
| --- | --- | --- |
| **Core** | Flutter + Dart (Android & iOS) | Node.js + TypeScript, Express 5 |
| **Real-time** | `socket_io_client` | Socket.io (WebSocket + long-polling) |
| **State / routing** | Riverpod (+ codegen), GoRouter | — |
| **Data** | Hive cache, flutter_secure_storage | PostgreSQL (Supabase) via `pg` pool |
| **Media** | image_picker, file_picker, video_player, just_audio, flutter_sound | Multer + Cloudinary |
| **Push** | Firebase Messaging + local notifications | Firebase Admin SDK (FCM) |
| **Security** | Session token in the Keychain/Keystore | Bcrypt, SHA-256 hashed session tokens, Helmet, CORS, rate limiting, Zod validation |

<details>
<summary><b>📂 Project structure</b></summary>

```text
Chat-App/
├── backend/
│   ├── migrations/              # SQL migrations (replies, security, receipts, reactions & blocks)
│   └── src/
│       ├── config/              # Firebase Admin, Socket.io server instances
│       ├── features/            # auth, chat, contacts, settings, users
│       ├── middleware/          # auth + param validation
│       ├── services/            # notification service (FCM)
│       ├── db.ts                # PostgreSQL pool
│       └── index.ts             # Express app + Socket.io entry
├── frontend/
│   ├── assets/stickers/         # bundled sticker packs (PNG)
│   ├── integration_test/        # README screenshot harness (demo data, no backend)
│   ├── lib/
│   │   ├── core/                # auth, network, storage, theme, router, widgets
│   │   └── features/            # app_shell, auth, chat, contacts, notification, profile, settings
│   ├── test/                    # unit + widget tests
│   └── tool/stickers/           # sticker art generator (SVG → PNG)
└── docs/                        # README images
```
</details>

<details>
<summary><b>🧩 How stickers work</b></summary>

A sticker is sent as an ordinary text message whose entire body is a token:

```text
[sticker:<pack>/<id>]        e.g.  [sticker:mochi/hi]
```

- **No backend or schema changes.** The token travels the normal text path, so the send queue, retries, replies, reactions and receipts all work unchanged.
- The app recognises the token (`lib/features/chat/domain/stickers/sticker_catalog.dart`) and draws the bundled image from `assets/stickers/<pack>/<id>.png`, without a bubble.
- Chat-list previews, reply quotes and push notifications show "😂 Sticker" instead of the raw token.
- The art is original and generated from code. Edit `frontend/tool/stickers/generate_stickers.py`, then run `python3 tool/stickers/generate_stickers.py` (requires `brew install librsvg`).
</details>

---

## 🚀 Run it locally

### Backend
```bash
cd backend
npm install
npm run dev     # ts-node
npm run build   # tsc
npm start       # node dist
```
The server reads its database, storage, Firebase and server settings from environment variables, e.g. `DATABASE_URL`, `CLOUDINARY_*`, `FIREBASE_SERVICE_ACCOUNT`, `PORT` and `CORS_ORIGINS`.

### Frontend
```bash
cd frontend
flutter pub get
flutter run
```
The client reads its backend URL from `frontend/.env` (`APICONFIG`, `SOCKET_URL`).

### Build the APK
```bash
cd frontend
flutter build apk --release   # → build/app/outputs/flutter-apk/app-release.apk
```

<details>
<summary><b>🗄 Database migrations</b></summary>

SQL migrations live in [`backend/migrations/`](backend/migrations) and are applied to the Supabase project, e.g. through the Supabase SQL editor.

| Migration | Purpose |
| --- | --- |
| `001_message_replies.sql` | Reply-to-message support |
| `002_security_and_performance.sql` | Security/performance hardening (RLS guidance) |
| `003_message_receipts.sql` | Delivery & read receipts |
| `004_reactions_and_block_visibility.sql` | Emoji reactions + persistent block visibility |
</details>

<details>
<summary><b>🔗 API overview</b></summary>

- `POST /api/auth/register|login`, `GET /api/auth/me`, `POST /api/auth/logout`, `POST /api/auth/password`, `POST /api/auth/verify-password`
- `GET|POST /api/auth/sessions`, `POST /api/auth/sessions/:id/revoke`, `POST /api/auth/sessions/others`
- `GET /api/chats`, `POST /api/chats/group`, `POST /api/chats/create/:contactId`, `GET /api/chats/:chatId`, `GET /api/chats/:chatId/messages`, `POST /api/chats/:chatId/messages`, `PATCH /api/chats/:chatId/messages/read`
- `PUT /api/chats/:chatId/messages/:messageId/reaction`, `DELETE /api/chats/:chatId/messages/:messageId`
- `GET /api/users/me`, `PUT /api/users/me`, `POST /api/users/avatar`, `POST /api/users/fcm-token`
- `GET /api/contacts`, `GET /api/contacts/blocked`, `GET /api/contacts/search?q=`, `POST /api/contacts`, `DELETE /api/contacts/:id`, `POST /api/contacts/:id/block`
- `GET /api/settings`, `PATCH /api/settings`
</details>

---

## 🧪 Testing

```bash
cd frontend
flutter test                     # unit + widget tests (auth, chat, stickers, profile, settings, core)
```

The README screenshots come from the **real app running on an iOS simulator** with in-memory demo data. No backend is contacted. To regenerate them:

```bash
cd frontend
flutter drive --driver=test_driver/screenshots.dart \
  --target=integration_test/screenshots_test.dart -d <simulator-id>
# → build/screenshots/*.png
```

---

<div align="center">

Built with Flutter, Node.js, Express, Socket.io, PostgreSQL/Supabase, Cloudinary, Firebase and Riverpod.

**If Teleflow made you smile, leave a ⭐. It really helps!**

Made with 💜 by **[Aygul](https://github.com/Aygulaaa)**

</div>
