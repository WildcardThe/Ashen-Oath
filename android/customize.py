"""Adjust the Android project Capacitor generates (android/android) for the game: landscape only, full screen with
the system bars hidden (immersive), a large memory heap, the game icon, and the build number as the app version.
Run from android/ after `npx cap add android`: python3 customize.py <build number>"""
import os, re, shutil, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(HERE, 'android')
build = int(sys.argv[1]) if len(sys.argv) > 1 else 1
APP = os.path.join(P, 'app', 'src', 'main')

def edit(path, fn):
    s = open(path, encoding='utf-8').read(); t = fn(s)
    if t == s: raise SystemExit(f'no change made to {path}')
    open(path, 'w', encoding='utf-8').write(t)

# landscape, large heap
def manifest(s):
    s = s.replace('<application', '<application android:largeHeap="true"', 1)
    s = re.sub(r'(<activity\b)', r'\1 android:screenOrientation="sensorLandscape"', s, count=1)
    return s
edit(os.path.join(APP, 'AndroidManifest.xml'), manifest)

# full screen theme (no title bar, drawn under the camera cut-out)
def styles(s):
    return s.replace('<style name="AppTheme.NoActionBar" parent="Theme.AppCompat.DayNight.NoActionBar">',
                     '<style name="AppTheme.NoActionBar" parent="Theme.AppCompat.DayNight.NoActionBar">\n'
                     '        <item name="android:windowFullscreen">true</item>\n'
                     '        <item name="android:windowLayoutInDisplayCutoutMode">shortEdges</item>', 1)
edit(os.path.join(APP, 'res', 'values', 'styles.xml'), styles)

# immersive mode: hide the status and navigation bars, they come back for a moment with a swipe from the edge
act = next(os.path.join(d, f) for d, _, fs in os.walk(os.path.join(APP, 'java')) for f in fs if f == 'MainActivity.java')
pkg = re.search(r'^package ([\w.]+);', open(act).read(), re.M).group(1)
open(act, 'w').write(f'''package {pkg};

import android.os.Bundle;
import android.view.View;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {{
    private void immersive() {{
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
    }}
    @Override public void onCreate(Bundle savedInstanceState) {{ super.onCreate(savedInstanceState); immersive(); }}
    @Override public void onWindowFocusChanged(boolean hasFocus) {{ super.onWindowFocusChanged(hasFocus); if (hasFocus) immersive(); }}
}}
''')

# version from the build number
def gradle(s):
    s = re.sub(r'versionCode \d+', f'versionCode {build}', s)
    return re.sub(r'versionName "[^"]*"', f'versionName "build-{build}"', s)
edit(os.path.join(P, 'app', 'build.gradle'), gradle)

# icon: the plain picture at every density (the adaptive-icon definitions are removed so it is used as is)
shutil.rmtree(os.path.join(APP, 'res', 'mipmap-anydpi-v26'), ignore_errors=True)
icon = Image.open(os.path.join(HERE, 'icon.png')).convert('RGBA')
for dens, px in {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}.items():
    d = os.path.join(APP, 'res', f'mipmap-{dens}'); os.makedirs(d, exist_ok=True)
    im = icon.resize((px, px), Image.LANCZOS)
    for n in ('ic_launcher.png', 'ic_launcher_round.png', 'ic_launcher_foreground.png'): im.save(os.path.join(d, n))
print('customized: landscape, immersive, large heap, icon, version', build)
