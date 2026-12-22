# Dork pemilihan template (≤25 baris)
- `nuclei -tl -tags exposure | wc -l`   # hitung dulu
- `nuclei -tl -tags exposure | grep -iE 'env|git|backup'`
- `ls http/exposures/configs | grep -iE 'laravel|codeigniter|dotenv'`
- `nuclei -t http/exposures/configs/laravel-env.yaml -u "$URL" -rl 20 -silent`
- `nuclei -t http/misconfiguration/ -u "$URL" -rl 10 -severity medium,high,critical`
- `nuclei -validate -t <template> | tail -1`
