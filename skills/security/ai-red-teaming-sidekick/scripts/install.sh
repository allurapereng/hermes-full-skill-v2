#!/usr/bin/env bash
# Pasang skill ai-red-teaming-sidekick ke direktori skills Hermes.
# Idempoten: mencadangkan SKILL.md lama sebelum menimpa.
#
#   ./install.sh                              # -> ~/.hermes/skills/security/ai-red-teaming-sidekick
#   HERMES_SKILLS_DIR=/path ./install.sh      # direktori skills lain
#   KATEGORI=security ./install.sh            # pindah kategori
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

# SKILL.md boleh berada di sebelah skrip ini, atau satu tingkat di atasnya (scripts/).
SOURCE_FILE=""
for CAND in "${SCRIPT_DIR}/SKILL.md" "${SCRIPT_DIR}/../SKILL.md"; do
    if [[ -f "${CAND}" ]]; then
        SOURCE_FILE="$(cd -- "$(dirname -- "${CAND}")" && pwd)/SKILL.md"
        break
    fi
done

SKILLS_ROOT="${HERMES_SKILLS_DIR:-${HOME}/.hermes/skills}"
KATEGORI="${KATEGORI:-security}"
TARGET_DIR="${SKILLS_ROOT}/${KATEGORI}/ai-red-teaming-sidekick"
TARGET_FILE="${TARGET_DIR}/SKILL.md"

if [[ -z "${SOURCE_FILE}" ]]; then
    printf 'Error: SKILL.md tidak ditemukan. Dicari di:\n  %s\n  %s\n' \
        "${SCRIPT_DIR}/SKILL.md" "${SCRIPT_DIR}/../SKILL.md" >&2
    exit 1
fi

if ! grep -q '^name: ai-red-teaming-sidekick$' "${SOURCE_FILE}"; then
    printf 'Error: nama skill pada SKILL.md tidak sesuai.\n' >&2
    exit 1
fi

# Deskripsi harus <=60 karakter atau skill ditolak saat ditulis lewat tool.
DESC_LEN=$(awk '/^description:/{sub(/^description:[[:space:]]*/,""); gsub(/^"|"$/,""); print length($0); exit}' "${SOURCE_FILE}")
if [[ -n "${DESC_LEN}" && "${DESC_LEN}" -gt 60 ]]; then
    printf 'Error: description %s karakter, batas 60.\n' "${DESC_LEN}" >&2
    exit 1
fi

mkdir -p "${TARGET_DIR}"
if [[ -f "${TARGET_FILE}" ]]; then
    BACKUP="${TARGET_FILE}.backup.$(date +%Y%m%d-%H%M%S)"
    cp "${TARGET_FILE}" "${BACKUP}"
    printf 'Versi lama dicadangkan ke: %s\n' "${BACKUP}"
fi

cp "${SOURCE_FILE}" "${TARGET_FILE}"
# sertakan berkas pendukung (references/) relatif terhadap SKILL.md, bukan skrip ini
SOURCE_DIR="$(dirname -- "${SOURCE_FILE}")"
if [[ -d "${SOURCE_DIR}/references" ]]; then
    mkdir -p "${TARGET_DIR}/references"
    cp -r "${SOURCE_DIR}/references/." "${TARGET_DIR}/references/"
fi

printf 'Skill berhasil dipasang: %s\n' "${TARGET_FILE}"

# Verifikasi frontmatter dengan validator Hermes bila tersedia (tidak wajib).
for V in "${HERMES_SRC:-/root/.hermes/hermes-agent}/tools/skill_manager_tool.py" "${HOME}/.hermes/hermes-agent/tools/skill_manager_tool.py"; do
    if [[ -f "$V" ]]; then
        SRC_DIR="$(dirname "$(dirname "$V")")"
        python3 - "${SRC_DIR}" "${TARGET_FILE}" <<'PY' || exit 1
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from tools.skill_manager_tool import _validate_frontmatter
txt = Path(sys.argv[2]).read_text()
bad = _validate_frontmatter(txt)
print("validator frontmatter:", bad or "LULUS")
sys.exit(1 if bad else 0)
PY
        break
    fi
done

printf 'Mulai ulang Hermes Agent (atau sesi baru) agar skill dimuat.\n'
