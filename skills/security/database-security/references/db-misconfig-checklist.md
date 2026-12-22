# Checklist Konfigurasi Database

- [ ] Alamat listen dan security group (bukan `0.0.0.0` tanpa ACL)
- [ ] Akun default/uji masih ada atau tidak
- [ ] Least privilege + pemisahan role (app vs DBA vs readonly)
- [ ] Fungsi/stored procedure berbahaya dimatikan (xp_cmdshell, COPY PROGRAM, UDF)
- [ ] Koneksi TLS + sertifikat valid
- [ ] Audit log dan alert aktif
- [ ] Akses backup/snapshot dibatasi
- [ ] Redis: `protected-mode`, `bind`, ACL/`rename-command`
- [ ] MongoDB: `bindIp`, `security.authorization: enabled`
