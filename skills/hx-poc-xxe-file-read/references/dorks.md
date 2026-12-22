# dorks.md — cari endpoint XML yang mem-parse entitas
## Mesin pencari aset (Shodan/FOFA/Censys)
```
http.title:"XML" http.component:"PHP" | body:"<wsdl:definitions" | "Content-Type: text/xml"
http.html:"simplexml_load_string" | http.html:"DOMDocument" port:80,443
```
## Google/Bing — batasi ke jalur XML
```
inurl:api inurl:xml -inurl:rss | inurl:soap inurl:?wsdl | inurl:import ext:xml
site:target.tld (inurl:xml OR inurl:soap OR inurl:import) | "Parse error" XML site:target.tld
```
## GitHub/GitLab code search
```
simplexml_load_string( -path:vendor | simplexml_load_string($_POST | new SimpleXMLElement($_REQUEST
DOMDocument loadXML LIBXML_NOENT | XMLReader::open( $_GET | file_get_contents("php://input")
```
## Pola URL sering rentan
```
/xmlrpc.php  /api/xml  /soap  /?xml=  /import?format=xml  /feed/parse  /saml/acs  /upload (xml)
```
## Penanda respons
- `Content-Type: text/xml` pada POST → parser XML di belakang.
- Body echo struktur sama (id/item) → field kandidat entitas.
- `PARSE_ERROR` + pesan libxml → lanjut payload `file://`.
