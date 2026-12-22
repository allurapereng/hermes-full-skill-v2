---
name: security-review
description: 'Use when reviewing code for secrets, input and auth flaws.'
vendor: impor-ecc
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# security-review

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/security-review/SKILL.md` (sumber asli).

# Security Review Skill

This skill ensures all code follows security best practices and identifies potential vulnerabilities.

## When to Activate

- Implementing authentication or authorization
- Handling user input or file uploads
- Creating new API endpoints
- Working with secrets or credentials
- Implementing payment features
- Storing or transmitting sensitive data
- Integrating third-party APIs

## Security Checklist

### 1. Secrets Management

#### FAIL: NEVER Do This
```typescript
const apiKey = "sk-proj-xxxxx"  // Hardcoded secret
const dbPassword = "password123" // In source code
```

#### PASS: ALWAYS Do This
```typescript
const apiKey = process.env.OPENAI_API_KEY
const dbUrl = process.env.DATABASE_URL

// Verify secrets exist
if (!apiKey) {
  throw new Error('OPENAI_API_KEY not configured')
}
```

#### Verification Steps
- [ ] No hardcoded API keys, tokens, or passwords
- [ ] All secrets in environment variables
- [ ] `.env.local` in .gitignore
- [ ] No secrets in git history (if one was committed, rotate it: rewriting history alone does not revoke it)
- [ ] Production secrets in hosting platform (Vercel, Railway)

### 2. Input Validation

#### Always Validate User Input
```typescript
import { z } from 'zod'

// Define validation schema
const CreateUserSchema = z.object({
  email: z.string().email(),
  name: z.string().min(1).max(100),
  age: z.number().int().min(0).max(150)
})

// Validate before processing
export async function createUser(input: unknown) {
  try {
    const validated = CreateUserSchema.parse(input)
    return await db.users.create(validated)
  } catch (error) {
    if (error instanceof z.ZodError) {
      return { success: false, errors: error.issues }
    }
    throw error
  }
}
```

#### File Upload Validation

The browser-reported MIME type (`file.type`) and file name are chosen by the
client and trivially spoofed. Use them only as a UX pre-check; the authoritative
check runs on the server against the file content.

```typescript
// Server side, after receiving the upload
import { fileTypeFromBuffer } from 'file-type'
import sharp from 'sharp'

const MAX_SIZE = 5 * 1024 * 1024 // 5MB
const ALLOWED_MIME = new Set(['image/jpeg', 'image/png', 'image/gif'])

async function validateFileUpload(buf: Buffer): Promise<{ ext: string; data: Buffer }> {
  if (buf.length > MAX_SIZE) {
    throw new Error('File too large (max 5MB)')
  }

  // Detect the real type from the content (magic bytes), not from the client
  const detected = await fileTypeFromBuffer(buf)
  if (!detected || !ALLOWED_MIME.has(detected.mime)) {
    throw new Error('Invalid file type')
  }

  // Magic bytes are only a first filter: a non-image with a valid signature
  // passes. Decode the whole image (sharp throws on invalid data; metadata()
  // reads only the header) and re-encode it, which also drops metadata and
  // trailing bytes. Store the re-encoded buffer, never the original upload.
  // limitInputPixels rejects images whose header declares huge dimensions
  // (pixel flood: a small file that decodes to gigabytes of memory).
  // animated: true keeps every GIF frame (by default only the first is read);
  // the pixel limit then applies to all frames together.
  // autoOrient() applies the EXIF orientation before re-encoding drops the tag.
  const format = detected.mime.slice('image/'.length) as 'jpeg' | 'png' | 'gif'
  const data = await sharp(buf, { limitInputPixels: 4096 * 4096, animated: true })
    .autoOrient()
    .toFormat(format)
    .toBuffer()

  // Store under a server-generated name with this extension;
  // never reuse the client-supplied file name or extension
  return { ext: detected.ext, data }
}
```

Also enforce the size limit at the proxy/framework body limit, so oversized
uploads are rejected before they are buffered. Store uploads outside the web
root (or serve them from a separate domain), and serve them with the
`Content-Type` of the detected type and `X-Content-Type-Options: nosniff`.

#### Verification Steps
- [ ] All user inputs validated with schemas
- [ ] File uploads restricted server-side (size, type detected from content, images decoded and re-encoded)
- [ ] No direct use of user input in queries
- [ ] Whitelist validation (not blacklist)
- [ ] Error messages don't leak sensitive info

###

## When to Use

- Diff menambah auth/authz, endpoint API, upload file, pembayaran, atau penanganan kredensial.
- Kode menyimpan/mengirim data sensitif atau mengintegrasikan API pihak ketiga.
- Review pre-commit/PR yang wajib lolos checklist keamanan sebelum merge.

- Bukan untuk: pentest live/black-box target atau audit infrastruktur; untuk PoC bug bounty pakai skill web-class-playbook / security.

## Alur kerja

1. Petakan diff (`git diff --cached --stat`) lalu cari kredensial hardcoded dan sink berbahaya (SQL mentah, `dangerouslySetInnerHTML`, `eval`).
2. Jalankan checklist body: secrets management, validasi input, upload (MIME + magic bytes + ukuran + nama), authz per objek, output encoding, rate limit.
3. Untuk tiap temuan catat `file:line`, kelas, dampak, dan patch minimal; bedakan blocker vs catatan.
4. Penopang otomatis: grep pola rahasia, gitleaks, semgrep; tetap review manual untuk konteks authz/IDOR.
5. Uji patch: satu input sah harus lolos, satu input berbahaya harus ditolak.

## Perintah nyata

```bash
git diff --cached --stat
git diff --cached | grep -nEi '(secret|password|passwd|token|api[_-]?key)[[:space:]]*[:=]'
gitleaks detect --no-git --source . --redact 2>/dev/null || true
semgrep --config p/owasp-top-ten .
npm audit --omit=dev 2>/dev/null || true
```

## Jebakan

- Hanya mencari string `secret`: lolos dari authz per objek (IDOR) dan SQL/command injection.
- Validasi MIME dari `Content-Type` klien bisa dipalsukan; cek magic bytes dan batasi ekstensi + ukuran.
- Env var berprefix publik (`NEXT_PUBLIC_`, `VITE_`) ikut ke bundle browser — bukan tempat rahasia.
- Escaping HTML tidak melindungi konteks atribut/URL/JS; dan `sanitize` yang salah konfigurasi tetap XSS.

## Verifikasi

- Setiap temuan punya `file:line` dan bukti yang bisa direproduksi.
- Grep ulang setelah patch: tidak ada lagi kecocokan pola rahasia pada diff.
- Satu kasus sah + satu kasus berbahaya diuji; keduanya memberi hasil berbeda.

## Sumber

Sumber asli: `affaan-m/ECC` — `.agents/skills/security-review/SKILL.md`

- https://owasp.org/www-project-top-ten/
- https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
- https://owasp.org/www-project-application-security-verification-standard/
- https://github.com/affaan-m/ECC
