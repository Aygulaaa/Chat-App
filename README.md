<div align="center">

<img src="docs/hero.jpg" alt="Teleflow" width="100%">

# Teleflow

A real-time chat app for Android and iOS, built with Flutter and Node.js.

[![Download APK](https://img.shields.io/badge/Download-Android%20APK-f29383?style=for-the-badge&logo=android&logoColor=white)](https://github.com/Aygulaaa/Chat-App/releases/latest)
&nbsp;
[![Version](https://img.shields.io/github/v/release/Aygulaaa/Chat-App?style=for-the-badge&color=6d5bd0&label=version)](https://github.com/Aygulaaa/Chat-App/releases)

</div>

<<<<<<< HEAD
## Screenshots
=======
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
>>>>>>> cd7b78c04169d488fe550f4222baf307021b400a

<div align="center">

| Chats | Conversation | Stickers | Sticker packs |
| :---: | :---: | :---: | :---: |
| <img src="docs/screenshots/chats.jpg" width="200"> | <img src="docs/screenshots/conversation.jpg" width="200"> | <img src="docs/screenshots/sticker_picker.jpg" width="200"> | <img src="docs/screenshots/sticker_pack_pip.jpg" width="200"> |
| **Group chat** | **Light theme** | **Profile** | **Themes** |
| <img src="docs/screenshots/group.jpg" width="200"> | <img src="docs/screenshots/light.jpg" width="200"> | <img src="docs/screenshots/profile.jpg" width="200"> | <img src="docs/screenshots/appearance.jpg" width="200"> |

</div>

## New in v1.1: stickers

Tap the smiley in the message bar to open the sticker picker. There are 26 free stickers in three packs, all bundled with the app, so they load instantly even without internet.

<div align="center">
<img src="docs/stickers/showcase.png" alt="Sticker packs: Mochi & Bao, Pip, Blobs" width="100%">
</div>

- **Mochi & Bao**: a bunny and a bear (hi, love, lol, sleepy, good night...)
- **Pip**: a penguin with a white die-cut outline, like Telegram stickers
- **Blobs**: big emoji faces

You can reply to stickers and react to them like any other message, and the ones you used recently show up first.

## Features

- Messages, typing status, online status and reactions update live over Socket.io
- Sent / delivered / read ticks; in groups, Message Info shows who has read a message
- Photos, videos, voice messages, files, stickers, replies (swipe a message) and emoji reactions
- Group chats with a group profile and member list
- Privacy settings: hide last seen, turn off read receipts, block users
- App lock with a passcode
- Active sessions list: log out other devices remotely; repeated wrong passwords lock the account for a while
- Dark themes (Midnight, Violet, Burgundy) and a light theme
- Chats and messages are cached locally, so the app opens offline

## Install

1. Download `Teleflow-v1.1.0.apk` from the [latest release](https://github.com/Aygulaaa/Chat-App/releases/latest).
2. Open it on your Android phone (you may need to allow installing apps from your browser or file manager).
3. If you have v1.0 installed, it updates in place and you stay logged in.

> [!NOTE]
> The backend is on Render's free plan, so the first request after a while can take around 30 seconds while the server starts up.

## Tech stack

| | Frontend (`frontend/`) | Backend (`backend/`) |
| --- | --- | --- |
| Core | Flutter, Dart | Node.js, TypeScript, Express 5 |
| Real-time | socket_io_client | Socket.io |
| State / routing | Riverpod (codegen), GoRouter | |
| Data | Hive, flutter_secure_storage | PostgreSQL (Supabase), `pg` |
| Media | image_picker, file_picker, video_player, just_audio, flutter_sound | Multer, Cloudinary |
| Push | firebase_messaging, flutter_local_notifications | Firebase Admin (FCM) |
| Security | session token in Keychain / Keystore | bcrypt, hashed session tokens, Helmet, CORS, rate limiting, Zod |

<details>
<summary><b>Project structure</b></summary>

```text
Chat-App/
├── backend/
│   ├── migrations/              # SQL migrations
│   └── src/
│       ├── config/              # Firebase Admin, Socket.io
│       ├── features/            # auth, chat, contacts, settings, users
│       ├── middleware/          # auth, param validation
│       ├── services/            # push notifications (FCM)
│       ├── db.ts                # PostgreSQL pool
│       └── index.ts             # Express + Socket.io entry point
├── frontend/
│   ├── assets/stickers/         # sticker images
│   ├── integration_test/        # screenshot test with fake data
│   ├── lib/
│   │   ├── core/                # auth, network, storage, theme, router, widgets
│   │   └── features/            # app_shell, auth, chat, contacts, notification, profile, settings
│   ├── test/                    # unit and widget tests
│   └── tool/stickers/           # script that draws the stickers
└── docs/                        # images for this README
```
</details>

<details>
<summary><b>How stickers work</b></summary>

A sticker is sent as a normal text message containing only a token:

```text
[sticker:<pack>/<id>]        for example [sticker:mochi/hi]
```

So the backend and database didn't need any changes, and replies, reactions, receipts and the retry queue work the same as for text. The app checks for the token (`lib/features/chat/domain/stickers/sticker_catalog.dart`) and shows the image from `assets/stickers/<pack>/<id>.png` instead of a bubble. Chat previews and push notifications show "Sticker" instead of the token.

The images are drawn by `frontend/tool/stickers/generate_stickers.py`. To change them, edit the script and run `python3 tool/stickers/generate_stickers.py` from `frontend/` (needs `brew install librsvg`).
</details>

## Running locally

### Backend
```bash
cd backend
npm install
npm run dev     # ts-node
npm run build   # tsc
npm start       # node dist
```
Environment variables: `DATABASE_URL`, `CLOUDINARY_*`, `FIREBASE_SERVICE_ACCOUNT`, `PORT`, `CORS_ORIGINS`.

### Frontend
```bash
cd frontend
flutter pub get
flutter run
```
The backend URL is read from `frontend/.env` (`APICONFIG`, `SOCKET_URL`).

### Build the APK
```bash
cd frontend
flutter build apk --release
# build/app/outputs/flutter-apk/app-release.apk
```

<details>
<summary><b>Database migrations</b></summary>

The SQL files in [`backend/migrations/`](backend/migrations) are run on the Supabase database (for example in the Supabase SQL editor).

| Migration | Purpose |
| --- | --- |
| `001_message_replies.sql` | Replies |
| `002_security_and_performance.sql` | Security and performance fixes (RLS) |
| `003_message_receipts.sql` | Delivered / read receipts |
| `004_reactions_and_block_visibility.sql` | Reactions, hiding messages from blocked users |
</details>

<details>
<summary><b>API</b></summary>

- `POST /api/auth/register|login`, `GET /api/auth/me`, `POST /api/auth/logout`, `POST /api/auth/password`, `POST /api/auth/verify-password`
- `GET|POST /api/auth/sessions`, `POST /api/auth/sessions/:id/revoke`, `POST /api/auth/sessions/others`
- `GET /api/chats`, `POST /api/chats/group`, `POST /api/chats/create/:contactId`, `GET /api/chats/:chatId`, `GET /api/chats/:chatId/messages`, `POST /api/chats/:chatId/messages`, `PATCH /api/chats/:chatId/messages/read`
- `PUT /api/chats/:chatId/messages/:messageId/reaction`, `DELETE /api/chats/:chatId/messages/:messageId`
- `GET /api/users/me`, `PUT /api/users/me`, `POST /api/users/avatar`, `POST /api/users/fcm-token`
- `GET /api/contacts`, `GET /api/contacts/blocked`, `GET /api/contacts/search?q=`, `POST /api/contacts`, `DELETE /api/contacts/:id`, `POST /api/contacts/:id/block`
- `GET /api/settings`, `PATCH /api/settings`
</details>

## Tests

```bash
cd frontend
flutter test
```

The screenshots above are taken by an integration test that runs the app on the iOS simulator with fake data:

```bash
cd frontend
flutter drive --driver=test_driver/screenshots.dart \
  --target=integration_test/screenshots_test.dart -d <simulator-id>
# saved to build/screenshots/
```

---

<div align="center">

Built with Flutter, Node.js, Express, Socket.io, PostgreSQL/Supabase, Cloudinary, Firebase and Riverpod.

**If Teleflow made you smile, leave a ⭐. It really helps!**

Made with 💜 by **[Aygul](https://github.com/Aygulaaa)**

</div>
