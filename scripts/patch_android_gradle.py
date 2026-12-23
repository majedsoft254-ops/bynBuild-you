from pathlib import Path
import re

root_candidates = [Path("android/build.gradle"), Path("android/build.gradle.kts")]
root_gradle = next((p for p in root_candidates if p.exists()), None)
if root_gradle is None:
    raise SystemExit("Android root Gradle file not found")

text = root_gradle.read_text(encoding="utf-8")
marker = "// MAJED_ADSL_CONTROL: disable broken WebView lint tasks"
if marker not in text:
    if root_gradle.suffix == ".kts":
        block = """\n\n// MAJED_ADSL_CONTROL: disable broken WebView lint tasks
subprojects {
    plugins.withId("com.android.library") {
        if (project.name == "webview_flutter_android") {
            tasks.configureEach {
                if (name.contains("lint", ignoreCase = true)) {
                    enabled = false
                }
            }
        }
    }
}
"""
    else:
        block = """\n\n// MAJED_ADSL_CONTROL: disable broken WebView lint tasks
subprojects {
    plugins.withId("com.android.library") {
        if (project.name == "webview_flutter_android") {
            tasks.configureEach { task ->
                if (task.name.toLowerCase().contains("lint")) {
                    task.enabled = false
                }
            }
        }
    }
}
"""
    text += block
    root_gradle.write_text(text, encoding="utf-8")

app_candidates = [Path("android/app/build.gradle"), Path("android/app/build.gradle.kts")]
app_gradle = next((p for p in app_candidates if p.exists()), None)
if app_gradle is None:
    raise SystemExit("Android app Gradle file not found")
app = app_gradle.read_text(encoding="utf-8")
app = re.sub(r"minSdk\s*=\s*flutter\.minSdkVersion", "minSdk = 21", app)
app = re.sub(r"minSdkVersion\s+flutter\.minSdkVersion", "minSdkVersion 21", app)
app_gradle.write_text(app, encoding="utf-8")
