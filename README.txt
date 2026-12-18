Quiziee - Android app (login + dashboard + offline questions)

BEFORE BUILDING: do the Firebase setup (FIREBASE-SETUP.txt), then paste your config into
app/src/main/assets/firebase-config.js. In step 6 add this authorized domain instead of github.io:
    appassets.androidplatform.net

OPTION A - build from your phone (no computer), using GitHub:
 1. Upload this folder's contents to a new GitHub repository (the .github folder must be included).
 2. Open the repo > Actions tab > "Build APK" > Run workflow. Wait about 5 minutes.
 3. Open the finished run > Artifacts > Quiziee-apk > download, unzip, open app-debug.apk, allow "install unknown apps".

OPTION B - on a computer: open this folder in Android Studio > Build > Build APK(s).

Questions and pictures are inside the app. Internet is needed only for login, dashboard and syncing.

[![Build APK](https://github.com/Ranavanshi/Quiziee_V4/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/Ranavanshi/Quiziee_V4/actions/workflows/build.yml)
