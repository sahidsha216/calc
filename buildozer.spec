[app]
title = Calculator
package.name = simplecalculator
package.domain = org.sahid

source.dir = .
source.include_exts = py
source.exclude_dirs = .github,.git,bin,.buildozer

version = 1.0

# Versions below are pinned on purpose - they are known to work together.
requirements = python3,kivy==2.3.0

orientation = portrait
fullscreen = 0

android.api = 33
android.minapi = 21
android.ndk = 25b
android.ndk_api = 21
android.archs = arm64-v8a
android.accept_sdk_license = True
android.allow_backup = True

p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
