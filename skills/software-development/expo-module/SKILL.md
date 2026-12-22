---
name: expo-module
description: 'Use when building or extending an Expo native module.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
    tags: [expo, native-module, config-plugin, swift, kotlin]
    triggers: [create-expo-module, expo-module.config.json, expo native view]
    related_skills: [add-app-clip, expo-ui]
---

# Expo module

Native modules and native views for Expo: scaffold with `create-expo-module`, write the module
DSL, wire a config plugin, and verify autolinking.

## When to use

- Creating a new Expo native module or native view (camera, sensors, system APIs).
- Adding Apple, Android, or web support to an existing Expo module with `add-platform-support`.
- Wrapping a platform SDK (Swift/Kotlin) for React Native consumption.
- Writing a config plugin that edits `Info.plist` or `AndroidManifest.xml` at prebuild.
- Debugging `expo-module.config.json`, autolinking, or lifecycle hooks.
- Bukan untuk: JS-only Expo SDK features, App Clip target setup (`add-app-clip`), or Expo UI
  component work (`expo-ui`).

## Alur

1. Pick the module type: `--local` for one app, standalone for reuse/monorepo/publish.
2. Scaffold with an explicit slug so non-interactive runs never fall back to `my-module`.
3. Choose platforms and feature examples deliberately (`Constant`, `Function`, `AsyncFunction`,
   `Event`, `View`, `ViewEvent`, `SharedObject`).
4. Replace the generated example code with the real implementation in `ios/` and `android/`.
5. Register the module in `expo-module.config.json` (standalone: package root; local: module root).
6. Add a config plugin only if native project files must change at prebuild.
7. Verify: prebuild, typecheck, run one valid and one invalid call.

## Perintah nyata

```bash
# Standalone module (keeps the example app unless --no-example)
npx create-expo-module@latest expo-key-value-store \
  --platform apple android --features Function AsyncFunction

# Local module, deterministic / non-interactive
EXPO_NONINTERACTIVE=1 npx create-expo-module@latest key-value-store \
  --local --name KeyValueStore --package expo.modules.keyvaluestore \
  --platform apple android --features Function AsyncFunction

# Extend an existing module to another platform
npx create-expo-module@latest add-platform-support

# Regenerate native projects after plugin/module changes
npx expo prebuild --clean

# Typecheck the module package
npx tsc --noEmit -p tsconfig.json
```

iOS module definition (Swift):

```swift
import ExpoModulesCore

public class MyModule: Module {
  public func definition() -> ModuleDefinition {
    Name("MyModule")
    Function("hello") { (name: String) -> String in "Hello \(name)!" }
  }
}
```

Android module definition (Kotlin):

```kotlin
package expo.modules.mymodule

import expo.modules.kotlin.modules.Module
import expo.modules.kotlin.modules.ModuleDefinition

class MyModule : Module() {
  override fun definition() = ModuleDefinition {
    Name("MyModule")
    Function("hello") { name: String -> "Hello $name!" }
  }
}
```

`expo-module.config.json` (standalone, at package root):

```json
{
  "platforms": ["apple", "android"],
  "apple": { "modules": ["MyModule"], "appDelegateSubscribers": [] },
  "android": { "modules": ["expo.modules.mymodule.MyModule"] }
}
```

Config plugin (synchronous `with*` functions, run at prebuild):

```ts
import { ConfigPlugin, withInfoPlist } from "expo/config-plugins";

const withMyConfig: ConfigPlugin<{ apiKey: string }> = (config, { apiKey }) => {
  return withInfoPlist(config, (cfg) => {
    cfg.modResults["MY_API_KEY"] = apiKey;
    return cfg;
  });
};
export default withMyConfig;
```

## Jebakan

- Non-interactive local scaffolding without a positional slug silently falls back to `my-module`.
- `--name` sets the native class name; it does **not** rename the directory.
- Local modules ignore `--no-example`, `--with-readme`, `--package-manager`; `--barrel` is local-only.
- Invalid platform values are ignored with a warning; if all are invalid it falls back to **all** platforms.
- `--features` is empty by default in non-interactive mode; `--full-example` equals `--features all`.
- `ViewEvent` pulls in `View`; do not scaffold view files for native-only modules.
- Standalone `expo-module.config.json` lives at package root, local at the module root inside
  `expo.autolinking.nativeModulesDir` (default `modules/`).
- Anything a config plugin writes to `Info.plist`/`AndroidManifest` ships in the app binary; keep
  secrets on a server, never in plugin props.

## Verifikasi

- `npx expo prebuild --clean` succeeds and the module appears in the generated project.
- Call the new function from JS once with a valid argument and once with a wrong type; the wrong
  call must throw, not silently pass.
- Re-run the same command twice; output must be identical (stable), not a one-off.
- Claim done only after the build/typecheck output is read, not after files are written.

## Sumber

- https://docs.expo.dev/modules/get-started/
- https://docs.expo.dev/modules/module-api/
- https://docs.expo.dev/modules/config-plugin-and-native-module-tutorial/
- https://github.com/expo/expo/tree/main/packages/create-expo-module
