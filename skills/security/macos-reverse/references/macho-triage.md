# Triase Mach-O

```bash
file ./app
lipo -info ./app
otool -hv ./app
otool -L ./app | head
codesign -dv --verbose=4 ./app 2>&1
codesign -d --entitlements :- ./app 2>/dev/null
```

Perhatikan: entitlements `com.apple.security.*` (terutama `disable-library-validation`,
`allow-jit`, `get-task-allow`), flag Hardened Runtime, Library Validation, dan daftar dylib/@rpath.
