#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
xcodebuild -version
swift test
device=$(xcrun simctl list devices available --json | python3 -c '
import json, sys
devices = json.load(sys.stdin)["devices"]
versions = sorted((k for k in devices if ".iOS-" in k),
                  key=lambda k: tuple(map(int,k.split(".iOS-")[1].split("-"))), reverse=True)
for version in versions:
    for device in devices[version]:
        if device["name"].startswith("iPhone") and device["isAvailable"]:
            print(device["udid"])
            sys.exit()
sys.exit("No available iPhone simulator runtime")
')
echo "Simulator $device"
xcrun simctl bootstatus "$device" -b
result=TestResults.xcresult
if [[ -e "$result" ]]; then result="TestResults-$(date +%s).xcresult"; fi
xcodebuild -project SciTaste.xcodeproj -scheme SciTaste -configuration Debug \
  -destination "platform=iOS Simulator,id=$device" -parallel-testing-enabled NO \
  -resultBundlePath "$result" test
