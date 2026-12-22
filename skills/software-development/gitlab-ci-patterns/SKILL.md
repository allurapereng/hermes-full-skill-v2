---
name: gitlab-ci-patterns
description: "Use when writing GitLab CI/CD pipeline YAML patterns."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- gitlab
- ci-cd
- yaml
- devops
triggers:
- menulis/meninjau .gitlab-ci.yml
- cache, artifact, environment, manual gate
- merge request pipeline & rules
dependencies:
- GitLab Runner
- GitLab CI/CD
metadata:
  hermes:
    category: software-development
---

# Gitlab ci patterns

## When to Use

Gunakan skill ini saat menulis atau meninjau pipeline GitLab CI/CD.

- Menyusun `.gitlab-ci.yml` multi-stage (build/test/deploy) dengan cache, artifact, dan `needs:`.
- Mengatur deploy berbasis environment, manual gate, protected branch/variable, atau review app.
- Merancang pipeline merge request, aturan `rules:`, atau security scanning dan scheduled pipeline.

- Bukan untuk: GitHub Actions, Jenkins, atau pipeline non-GitLab lain; bukan juga untuk mendiagnosis runner yang offline/penuh (itu troubleshooting infrastruktur runner), atau menulis kode aplikasi yang diuji pipeline.

## Alur kerja

1. Baca `.gitlab-ci.yml` yang ada beserta `include:`; catat stage, image, runner tag, dan variabel yang dipakai.
2. Pin image ke tag spesifik (mis. `node:20`), hindari `latest`.
3. Susun job per stage; gunakan `needs:` untuk dependensi DAG dan `rules:` untuk kontrol kapan job jalan (MR, branch, tag).
4. Tetapkan cache dengan `key:` yang memuat lockfile/ref yang relevan; artifact dengan `expire_in` dan `reports:` bila perlu.
5. Deploy: `environment:` + `when: manual` + aturan protected; rahasia lewat CI/CD variables (masked/protected), bukan teks.
6. Validasi YAML dengan CI Lint sebelum commit; jalankan `gitlab-ci-local --list` bila ingin cek lokal.
7. Verifikasi pipeline MR/commit nyata: stage hijau, artifact ada, deploy tidak jalan otomatis.

## Perintah kunci

```
stages:
  - build
  - test
  - deploy

variables:
  DOCKER_DRIVER: overlay2
  DOCKER_TLS_CERTDIR: "/certs"

build:
  stage: build
  image: node:20
  script:
    - npm ci
    - npm run build
  artifacts:
    paths:
      - dist/
    expire_in: 1 hour
  cache:
    key: ${CI_COMMIT_REF_SLUG}
    paths:
      - node_modules/

test:
  stage: test
  image: node:20
  script:
    - npm ci
    - npm run lint
    - npm test
  coverage: '/Lines\s*:\s*(\d+\.\d+)%/'
  artifacts:
    reports:
      coverage_report:
        coverage_format: cobertura
        path: coverage/cobertura-coverage.xml

deploy:
  stage: deploy
  image: bitnami/kubectl:latest
  script:
    - kubectl apply -f k8s/
    - kubectl rollout status deployment/my-app
  only:
    - main
  environment:
    name: production
    url: https://app.example.com
```
```
build-docker:
  stage: build
  image: docker:24
  services:
    - docker:24-dind
  before_script:
    - printf '%s' "$CI_REGISTRY_PASSWORD" | docker login --username "$CI_REGISTRY_USER" --password-stdin "$CI_REGISTRY"
  script:
    - docker build -t $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA .
    - docker build -t $CI_REGISTRY_IMAGE:latest .
    - docker push $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA
    - docker push $CI_REGISTRY_IMAGE:latest
  only:
    - main
    - tags
```
```
.deploy_template: &deploy_template
  image: bitnami/kubectl:latest
  before_script:
    - kubectl config set-cluster k8s --server="$KUBE_URL" --certificate-authority="$KUBE_CA_FILE"
    - kubectl config set-credentials admin --token="$KUBE_TOKEN"
    - kubectl config set-context default --cluster=k8s --user=admin
    - kubectl config use-context default

deploy:staging:
  <<: *deploy_template
  stage: deploy
  script:
    - kubectl apply -f k8s/ -n staging
    - kubectl rollout status deployment/my-app -n staging
  environment:
    name: staging
    url: https://staging.example.com
  only:
    - develop

deploy:production:
  <<: *deploy_template
  stage: deploy
  script:
    - kubectl apply -f k8s/ -n production
    - kubectl rollout status deployment/my-app -n production
  environment:
    name: production
    url: https://app.example.com
  when: manual
  only:
    - main
```

## Verifikasi pipeline

```bash
# validasi YAML lewat API CI Lint GitLab
curl --request POST --header "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  --data-urlencode "content@.gitlab-ci.yml" \
  "https://gitlab.com/api/v4/projects/$PROJECT_ID/ci/lint"

# cek lokal tanpa push (opsional, butuh docker)
npx --yes gitlab-ci-local --list
```

## Aturan kerja

- The task is unrelated to gitlab ci patterns
- You need a different domain or tool outside this scope
- Clarify goals, constraints, and required inputs.
- Apply relevant best practices and validate outcomes.
- Provide actionable steps and verification.
- Automate GitLab-based CI/CD
- Implement multi-stage pipelines
- Deploy to Kubernetes from GitLab
- Implement GitOps workflows
- build
- test
- deploy
- npm ci
- npm run build
- dist/
- node_modules/

## Rujukan

- references/asli.md

## Jebakan

- Jangan mencampur `only`/`except` dengan `rules` di job/stage yang sama; perilakunya membingungkan dan mudah salah.
- `cache` global dengan `key` tetap bisa bentrok antar branch; sertakan `${CI_COMMIT_REF_SLUG}` atau hash lockfile.
- `npm ci` gagal bila lockfile tidak ada/tidak sinkron; `yarn` butuh `--frozen-lockfile` untuk reproducibility.
- Artifact tanpa `expire_in` menumpuk dan memenuhi storage; artifact besar lebih baik di cache/registry.
- `when: manual` tetap butuh hak akses ke protected environment; jangan anggap semua user bisa deploy.
- Docker-in-Docker butuh `DOCKER_TLS_CERTDIR` dan service `docker:dind`; tanpa itu `docker login`/build gagal.
- `needs:` hanya boleh menunjuk job di stage yang sama/lebih awal; dependency melingkar ditolak.
- `rules:if` dengan variabel yang tidak ada dievaluasi sebagai string kosong, bukan error.
- Variabel protected hanya tersedia di branch/tag protected; pipeline MR dari fork tidak mendapatkannya.

## Guardrail

- Jangan pernah menulis token/secret ke `.gitlab-ci.yml`; gunakan CI/CD variables masked+protected.
- Jangan membuat deploy produksi berjalan otomatis tanpa gate kecuali diminta eksplisit.
- Jangan melemahkan protected branch/environment atau menambah `allow_failure: true` pada job keamanan tanpa alasan.
- Pin image produksi ke digest/tag spesifik; jangan `latest`.
- Jangan menghapus job atau stage yang sudah ada tanpa memahami dependensinya.

## Kriteria selesai

- `.gitlab-ci.yml` lolos CI Lint (atau `gitlab-ci-local --list`).
- Pipeline MR menjalankan job yang diharapkan; stage build/test/deploy terpisah dan `needs` benar.
- Cache dan artifact terisi; artifact punya `expire_in`.
- Deploy produksi butuh manual/protected; tidak ada secret di file.
- Tidak ada error YAML/`rules` yang muncul di pipeline nyata.

## Sumber

- https://docs.gitlab.com/ci/yaml/
- https://docs.gitlab.com/ci/caching/
- https://docs.gitlab.com/ci/environments/
- https://docs.gitlab.com/ci/pipelines/merge_request_pipelines/
