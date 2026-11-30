# 📱 Teleflow — Flutter app

This folder is the mobile client of **Teleflow**.
👉 Screenshots, features and the full setup guide are in the [main README](../README.md).

## Quick start

```bash
flutter pub get
dart run build_runner build   # generates Riverpod providers (*.g.dart)
flutter run
```

The backend URL is read from `.env` (`APICONFIG`, `SOCKET_URL`).

## Inside `lib/`

```text
lib/
├── core/        # router, theme, network, secure storage, DI, shared widgets
└── features/    # app_shell · auth · chat · contacts · notification · profile · settings
    └── <feature>/
        ├── data/          # models, remote data sources, repository implementations
        ├── domain/        # entities, repository contracts, use cases
        └── presentation/  # pages, widgets, Riverpod providers
```

## Tests

```bash
flutter test
```
