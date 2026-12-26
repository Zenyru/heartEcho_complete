# HeartEcho phone app

One app, two ways to open it:

- **Android:** a normal app file (`.apk`). It finds the band by itself over Bluetooth. No PC, cable or internet needed.
- **iPhone:** the same app as a web page, opened in the free **Bluefy** browser. (Apple doesn't let Safari use Bluetooth.) In Safari, **Share > Add to Home Screen** makes it open full screen like an app, also without internet, but only the demo works there.

The band's code is in [`../heartEcho_esp32`](../heartEcho_esp32/heartEcho_esp32.ino). The steps to upload it are at the top of that file.

## Work on it

Needs Node 24, and for the Android file also Java 21 and the Android SDK.

    npm install
    npm run dev        opens it in the browser
    npm test           checks the session rules
    npm run build      makes the web version in dist/
    npm run icons      draws all icons again from tools/logo.mjs

GitHub also builds a test Android app after every push: Actions > Phone app and band > HeartEcho-test-app.

## Good to know

- **No smoothing.** The app shows exactly the number the band sends.
- **A session:** 20 seconds sitting still, then 1, 3 or 5 minutes of breathing, then the results. If you get stressed near the end, it adds 30 seconds, up to 90.
- **Voice lines** are in `assets/voice`. To change one, put the new recording through `tools/voice.sh` and build again.
- **Same brain as the website:** the breathing patterns, calm score and music come from the website's own files in `../src/lib` and `../public/music`.
