# Peta cepat jalur serangan AD

| Jalur | Prasyarat | Petunjuk alat |
|-------|-----------|---------------|
| Kerberoast | Akun ber-SPN | GetUserSPNs / Rubeus |
| AS-REP Roast | Tidak butuh pre-auth | GetNPUsers |
| ESC1 | Template bisa enroll + SAN bisa ditentukan | Certipy |
| ESC8 | HTTP enrollment + relay | ntlmrelayx |
| ACL → DA | GenericAll/WriteDacl pada user/grup | BloodHound |
| NTLM Relay | Signing tidak diwajibkan | Responder + relay |

Selalu: izin → enumerasi → nilai jalur → verifikasi minimal → cleanup.

ESC lain (ESC2–ESC17) bergantung pada kombinasi EKU, enrollment agent, dan
kontrol CA; jalankan `certipy find -vulnerable` untuk melihat yang berlaku.
