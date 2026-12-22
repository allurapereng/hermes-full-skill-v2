# Checklist Cloud / K8s (ringkas)

## IMDS
- [ ] SSRF mencapai `169.254.169.254`?
- [ ] IMDSv2 diwajibkan (bukan opsional)?
- [ ] IAM role yang dikembalikan: seberapa luas izinnya?
- [ ] Hop limit untuk pod (EKS: `HttpPutResponseHopLimit=1`)?

## K8s berisiko tinggi
- [ ] Terlalu banyak binding `cluster-admin`?
- [ ] Secret diekspos lewat env/annotation?
- [ ] Kombinasi privileged + hostPID/hostPath?
- [ ] Anonymous auth / port apiserver tidak aman (`--insecure-port`)?
- [ ] ServiceAccount default dengan `automountServiceAccountToken: true`?
- [ ] Role wildcard (`resources: ["*"]`, `verbs: ["*"]`)?
- [ ] `system:masters` dipakai user biasa?

## Container
- [ ] Berjalan sebagai root / `allowPrivilegeEscalation: true`?
- [ ] Bisa memuat modul kernel / `/var/run/docker.sock` ter-mount?
- [ ] `hostNetwork` / `hostIPC` tanpa alasan?
