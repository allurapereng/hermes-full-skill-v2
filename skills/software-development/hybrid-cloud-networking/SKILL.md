---
name: hybrid-cloud-networking
description: 'Use when linking on-prem to cloud via VPN or circuit.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [hybrid-cloud, vpn, direct-connect, expressroute, bgp, networking]
triggers:
  - "hubungkan data center on-prem ke AWS / Azure / GCP"
  - "desain site-to-site VPN, Direct Connect, atau ExpressRoute"
  - "BGP antar gateway cloud dan router on-prem"
  - "troubleshoot MTU, asymmetric routing, atau CIDR overlap"
dependencies:
  - akses ke akun/subscription cloud dan router on-prem
  - rentang IP dan ASN yang sudah disetujui
metadata:
  hermes:
    category: software-development
---

# Hybrid cloud networking

Merancang koneksi on-prem ke AWS/Azure/GCP lewat IPsec VPN, Direct Connect, atau
ExpressRoute, termasuk BGP, routing table, MTU, dan verifikasi jalur.

## When to Use

- Menghubungkan kantor/data center ke VPC/VNet/VPC network dengan rute privat.
- Memilih antara VPN (cepat, internet) vs circuit dedicated (bandwidth/stabilitas).
- Integrasi BGP antar router on-prem dan gateway cloud (transit gateway / vWAN).
- Mendiagnosis koneksi hybrid yang flapping, lambat, atau kehilangan packet besar.

- Bukan untuk: VPN akses pengguna individual (pakai WireGuard/Tailscale/OpenVPN), firewall L7, atau routing antar-region di dalam satu cloud tanpa komponen on-prem.

## Pilihan koneksi

| Opsi | Cocok untuk | Catatan |
|---|---|---|
| Site-to-Site VPN | pita sedang, cepat dipasang | lewat internet; AWS menyebut hingga 1,25 Gbps per tunnel |
| Direct Connect / ExpressRoute / Interconnect | pita besar, latensi stabil | dedicated; **tidak otomatis terenkripsi** — tambahkan MACsec atau VPN di atasnya |
| VPN di atas Direct Connect | enkripsi + jalur privat | dua jalur terpisah: circuit untuk rute privat, VPN untuk enkripsi |
| Transit Gateway / vWAN | banyak VPC/VNet + banyak lokasi | hub-and-spoke; jangan peer VPC satu per satu |

Topologi umum:

```
On-Premises Datacenter
        ↓  IPsec VPN / Direct Connect (BGP)
Transit Gateway (AWS) / vWAN (Azure)
        ├── Production VPC/VNet
        ├── Staging VPC/VNet
        └── Development VPC/VNet
```

## Alur

1. Kunci CIDR semua jaringan (on-prem + setiap VPC/VNet) dan pastikan tidak tumpang tindih.
2. Pilih ASN unik: AWS side default 64512, Azure gateway default 65515, on-prem jangan memakai ASN publik milik orang lain.
3. Putuskan routing: BGP (dinamis, lebih tahan failover) atau static (`static_routes_only = true`).
4. Provision gateway + koneksi; dua tunnel ke dua IP publik on-prem.
5. Advertise hanya prefix yang perlu; jangan mengiklankan `10.0.0.0/8` seluruhnya.
6. Set rute di VPC/VNet (propagasi dari VGW atau static route ke TGW), lalu uji dua arah.
7. Siapkan DNS hybrid (conditional forwarder ke resolver cloud atau sebaliknya) sebelum cutover.
8. Uji failover: matikan satu tunnel, pastikan jalur lain membawa trafik dalam SLA.

## Perintah nyata

```hcl
resource "aws_vpn_gateway" "main" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "main-vpn-gateway" }
}

resource "aws_customer_gateway" "main" {
  bgp_asn    = 65000
  ip_address = "203.0.113.1"
  type       = "ipsec.1"
}

resource "aws_vpn_connection" "main" {
  vpn_gateway_id      = aws_vpn_gateway.main.id
  customer_gateway_id = aws_customer_gateway.main.id
  type                = "ipsec.1"
  static_routes_only  = false
}
```

```hcl
resource "azurerm_virtual_network_gateway" "vpn" {
  name                = "vpn-gateway"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  type                = "Vpn"
  vpn_type            = "RouteBased"
  sku                 = "VpnGw1"

  ip_configuration {
    name                          = "vnetGatewayConfig"
    public_ip_address_id          = azurerm_public_ip.vpn.id
    private_ip_address_allocation = "Dynamic"
    subnet_id                     = azurerm_subnet.gateway.id
  }
}
```

```bash
# AWS: lihat status tunnel dan telemetry
aws ec2 describe-vpn-connections --vpn-connection-ids vpn-0123456789abcdef0 \
  --query 'VpnConnections[].VgwTelemetry[].[OutsideIpAddress,Status,LastStatusChange]'
aws ec2 describe-vpn-connection-telemetry --vpn-connection-id vpn-0123456789abcdef0

# AWS: transit gateway + propagasi rute
aws ec2 create-transit-gateway --description "hybrid-hub"
aws ec2 enable-vgw-route-propagation --gateway-id tgw-0123 --route-table-id rtb-0123

# Azure: status koneksi
az network vpn-connection show -g rg-hybrid -n to-onprem --query connectionStatus
az network vnet-gateway list -g rg-hybrid --query "[].{name:name,sku:sku,status:provisioningState}"
```

## Jebakan

- **CIDR overlap.** VPC `10.0.0.0/16` dan VLAN on-prem `10.0.1.0/24` tidak bisa dirutekan lewat VPN; butuh re-IP atau NAT/SNAT — rencanakan sebelum provisioning.
- **Asymmetric routing.** Dua jalur (VPN + DX, atau dua tunnel) dengan prefix sama membuat firewall stateful membuang paket balasan; pakai BGP dengan AS-path/med yang benar atau rute floating.
- **MTU.** Overhead IPsec membuat paket besar terfragmentasi atau hilang; clamp MSS (~1.379 byte untuk TCP over IPsec) atau naikkan MTU jalur, lalu uji dengan `ping -M do -s 1400`.
- **Dua tunnel ke satu perangkat/bangunan bukan redundansi fisik.** Satu power feed atau satu router tetap satu titik gagal.
- **Direct Connect tanpa enkripsi.** Circuit dedicated tidak melindungi data dengan sendirinya; MACsec hanya pada port tertentu, jadi sering perlu VPN di atasnya.
- **Advertise prefix terlalu luas.** Mengiklankan `10.0.0.0/8` atau default route menarik trafik yang tidak seharusnya, termasuk traffic internet.
- **Static route tanpa BGP.** `static_routes_only = true` mematikan pertukaran rute dinamis; failover jadi manual.
- **Lupa rute balik.** Gateway cloud bisa up, tetapi subnet on-prem tidak punya route ke VPC — cek tabel rute kedua sisi.
- **Angka throughput adalah contoh.** Kapasitas per tunnel/SKU bergantung pada SKU, jumlah tunnel, dan fitur (AWS 1,25 Gbps per tunnel; angka SKU Azure berubah) — verifikasi dokumen terbaru, jangan janjikan SLA dari tabel lama.

## Verifikasi

- `describe-vpn-connections`/`az network vpn-connection show` menunjukkan status `available`/`Connected` untuk **kedua** tunnel.
- Ping dan TCP dari VM di VPC ke host on-prem (dan sebaliknya) berhasil untuk paket MTU penuh.
- Tabel rute (`aws ec2 describe-route-tables`, `az network vnet-gateway show`) memuat prefix yang diharapkan dan tidak ada prefix bocor.
- Failover teruji: satu tunnel dimatikan, sesi BGP pindah, trafik tetap jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah Terraform apply.

## Rujukan

- references/asli.md
- references/direct-connect.md

## Sumber

- https://docs.aws.amazon.com/vpn/latest/s2svpn/VPC_VPN.html — Site-to-Site VPN AWS dan batas tunnel.
- https://docs.aws.amazon.com/directconnect/latest/UserGuide/Welcome.html — Direct Connect: dedicated vs hosted, MACsec.
- https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-about-vpngateways — VPN Gateway Azure, SKU, dan route-based.
- https://cloud.google.com/network-connectivity/docs/interconnect — Cloud Interconnect untuk GCP.
