#!/bin/bash
# build.sh <out.apk>: the tiny app, with the runner's own Android SDK.
set -euo pipefail
cd "$(dirname "$0")"; out="$1"
tools="$ANDROID_HOME/build-tools/$(ls "$ANDROID_HOME/build-tools" | grep -E '^3[56]' | sort -V | tail -1)"
jar="$(ls -d "$ANDROID_HOME"/platforms/android-3[56]*/android.jar | sort -V | tail -1)"
w=$(mktemp -d); mkdir -p "$w/gen" "$w/classes"
"$tools/aapt2" compile --dir res -o "$w/res.zip"
"$tools/aapt2" link -o "$w/base.apk" -I "$jar" --manifest AndroidManifest.xml --java "$w/gen" "$w/res.zip"
javac -nowarn -d "$w/classes" -classpath "$jar" $(find src "$w/gen" -name '*.java')
"$tools/d8" --min-api 30 --lib "$jar" --output "$w" $(find "$w/classes" -name '*.class')
(cd "$w" && zip -q base.apk classes.dex)
"$tools/zipalign" -f 4 "$w/base.apk" "$w/a.apk"
keytool -genkeypair -keystore "$w/k.jks" -storepass android -keypass android -alias a -keyalg RSA -validity 30 -dname CN=lab
"$tools/apksigner" sign --ks "$w/k.jks" --ks-pass pass:android --out "$out" "$w/a.apk"
