---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "私人網路"
nav_order: 1
parent: Deploy on GKE
grand_parent: Choose your deployment
---

# 在 GKE 上使用私人網路

根據預設，Google Kubernetes Engine (GKE) 遷移部署會透過可路由（通常為公開）的端點存取來源叢集、目標叢集和 Cloud Storage。您可以將每個資料路徑設為私人，讓遷移資料都不會經過公用網際網路。對於相同區域內的遷移，私人路由並不會提升效能，而是作為一種安全性與合規性控制機制。

設定私人連線為選用項目，並依資料路徑（即「路段」(_leg_)）個別套用。各路段彼此獨立，因此您可以將部分路段設為私人，其他路段維持公開。

請依照[在 Google Kubernetes Engine (GKE) 上部署]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploying-to-gke/)完成完整部署（複製映像檔並設定 `migration_release`），並將本頁所述的連線變數加入 `terraform apply` 命令。
{: .note }

這些連線機制專屬於 Google Cloud Platform (GCP)。Private Service Connect 和 VPC 對等互連無法為託管於其他雲端或內部部署環境的來源或目標提供連線。這類連線需要 VPN 或專用互連，而 GKE 部署路徑不會設定其中任何一項。
{: .note }

## 資料路段

下表列出每個資料路段及其私人組態選項。

| 路段 | 流量類型 | 私人組態 |
|:----|:----------------|:-----------------------|
| 目標寫入 | 寫入目標叢集的文件 | 將 `target_connectivity` 設為 `psc_consumer` 或 `vpc_peering` |
| 來源讀取 | 從來源叢集讀取的資料（快照與 Proxy 流量） | 將 `source_connectivity` 設為 `psc_consumer` 或 `vpc_peering` |
| 快照儲存空間 | 寫入 Cloud Storage 及從中讀取的快照資料 | 將 `gcs_connectivity` 設為 `private_google_access`（預設） |
| 即時擷取 Proxy 輸入流量 | 傳送至擷取 Proxy 的用戶端流量 | GKE 上的內部負載平衡器（自動） |
| 控制層 | 操作人員執行的 `kubectl` 與 Helm 命令 | 私人端點，並縮小授權範圍 |

## 使用 Private Service Connect 連接來源與目標

當叢集以 GCP PSC 服務連結的形式發布時（例如公開私人端點的代管 OpenSearch 服務），請以取用者模式使用 Private Service Connect (PSC)。若要設定 PSC 連線，請依照下列步驟操作：

1. 取得提供者的服務連結 URI，以及其傳輸層安全性 (TLS) 憑證所簽發的主機名稱。請要求提供者將您的專案加入服務連結的取用者接受清單，或確認其會自動接受連線。
1. 設定該路段並提供 `dns_name`，讓端點可透過主機名稱並以有效的 TLS 存取：

   ```hcl
   target_connectivity = {
     mode               = "psc_consumer"
     service_attachment = "projects/<PRODUCER_PROJECT>/regions/<REGION>/serviceAttachments/<ATTACHMENT_NAME>"
     dns_name           = "myservice-myproj.example.com"
   }
   ```
{% include copy.html %}

   當您設定 `dns_name` 時，Terraform 會建立私人 Cloud DNS 區域，將主機名稱解析為 PSC 端點的內部 IP 位址，讓用戶端能以實際憑證驗證 TLS。只有在您打算透過 IP 位址連線且不驗證憑證時，才省略 `dns_name`。
1. 套用組態，然後讀取主機名稱（建議）或原始 IP 位址：

   ```bash
   terraform output target_private_fqdn       # hostname
   terraform output target_private_endpoint   # IP address fallback
   ```
{% include copy.html %}

1. 若提供者端未自動核准連線，請在提供者端核准連線。套用組態會建立連接至提供者服務連結的 PSC 端點。若該連結採用手動接受，連線會維持在待處理狀態，直到提供者核准為止。在進行遷移前，請確認連線已達到已接受狀態。若要驗證取用者端，請執行下列命令：

   ```bash
   gcloud compute forwarding-rules describe <FORWARDING_RULE_NAME> --region <REGION> \
     --format='value(pscConnectionStatus)'
   ```
{% include copy.html %}

   其值必須為 `ACCEPTED`，而非 `PENDING`。
1. 在遷移中使用該端點。端點不會自動注入。請將主機名稱加入工作流程組態的 `targetClusters` 或 `sourceClusters` 項目中，作為叢集的 `endpoint`，例如 `https://myservice-myproj.example.com:9200`。請使用提供者服務所監聽的連接埠。代管服務通常使用 9200 以外的連接埠。若您省略了 `dns_name`，請改用 IP 位址並且不驗證憑證。

## 使用 VPC 對等互連連接來源與目標

當叢集位於您可與之建立對等互連連線的另一個 GCP VPC 中時，請使用 VPC 對等互連。若要為來源或目標叢集設定 VPC 對等互連，請依照下列步驟操作：

1. 確認對等 VPC 的子網路範圍不會與部署的 `subnet_cidr`、`pods_cidr` 或 `services_cidr` 重疊。
2. 設定該路段：

   ```hcl
   source_connectivity = {
     mode               = "vpc_peering"
     peer_vpc_self_link = "projects/their-project/global/networks/their-vpc"
   }
   ```
{% include copy.html %}

3. 此組態只會建立您這一端的對等互連。VPC 對等互連不具遞移性，因此對等端必須建立回到您 VPC 的對應對等互連連線。若要驗證對等互連連線狀態，請執行下列命令：

   ```bash
   terraform output source_peering_state
   ```
{% include copy.html %}

   在對等互連連線的兩端都建立後，狀態會變為 `ACTIVE`。對等端也必須設定防火牆規則，允許您的子網路與 Pod 範圍存取叢集連接埠。此外，對等端必須設定 DNS，以透過對等互連連線解析叢集主機名稱。
4. 叢集會保留其自身的端點 URL。請照常將叢集的端點 URL 加入工作流程組態——流量現在會透過對等互連連線以私人方式路由。

## 使用 Private Google Access 的快照儲存空間

`gcs_connectivity` 變數預設為 `private_google_access`，這會在遷移子網路上啟用 Private Google Access，讓節點能透過 Google 的私人網路存取 Cloud Storage。當 Terraform 模組建立 VPC 時，您無須執行任何動作。若要停用 Private Google Access，請將模式設為 `none`。

若您提供現有的子網路（`create_vpc = false`），Terraform 不會管理該子網路，也無法設定此旗標。請自行在該子網路上啟用 Private Google Access：

```bash
gcloud compute networks subnets update <SUBNET_NAME> --region <REGION> \
  --enable-private-ip-google-access
```
{% include copy.html %}

若您的組織強制執行會拒絕標準 Google API 端點的 VPC Service Controls 範圍，請依照組織的範圍與 DNS 組態，將 Google API 流量透過受限端點路由。
{: .note }

### repository-gcs 外掛程式的來源叢集先決條件

回填（Backfill）會將來源叢集的快照建立至 Cloud Storage，這需要來源支援 Cloud Storage 快照儲存庫。Elasticsearch 8.0 及更新版本已內建此支援。若您的來源叢集執行 Elasticsearch 7.x 或更早版本，或任何版本的 OpenSearch，請在每個來源節點上安裝 `repository-gcs` 外掛程式，然後重新啟動節點：

```bash
bin/elasticsearch-plugin install --batch repository-gcs
```
{% include copy.html %}

無論您是否設定私人網路，都只需在來源叢集上安裝 `repository-gcs` 外掛程式。
{: .note }

## 即時擷取 Proxy 輸入流量

Capture and Replay 遷移會在來源叢集前方放置擷取 Proxy：來源用戶端連線至 Proxy，Proxy 會將流量轉送至來源，同時將流量鏡像至 Apache Kafka，供 Traffic Replayer 使用。Proxy 會透過 Kubernetes Service 公開。

在 GKE 上，Proxy 的 Service 會加上註解，以根據部署的雲端供應商（由 `cloudProvider` Helm 值指定）佈建內部負載平衡器。Proxy 會取得 VPC 內的私人 IP 位址，確保輸入流量不會經過公用網際網路。每次遷移都不需要額外的組態。在部署期間設定 `cloudProvider: gcp` 即已足夠。

使用內部負載平衡器時，請考量下列事項：

- 內部負載平衡器位於遷移子網路中。與其他私人連線路徑相同，來源用戶端必須透過 VPC 存取它——無論是透過 VPC 對等互連、VPN 或相同的 VPC。
- 只有在您需要公開的 Proxy 端點時，才將 Proxy 的 `internetFacing` 選項設為 `true`。根據預設，此選項未設定，Proxy 會維持私人狀態。
- Traffic Replayer 與目標之間的連線使用前述章節中設定的 `target_connectivity` 設定。Kafka 在叢集內部執行，因此兩者都不需要額外的私人網路組態。

## 控制層隱私

設定 `enable_private_endpoint = true` 可從 GKE 控制層移除公開 IP 位址。這只會影響操作人員與持續整合系統使用 `kubectl` 和 Helm 存取叢集的方式，叢集內的遷移工作負載不受影響。啟用此選項時，適用下列要求：

- 將 `master_authorized_cidrs` 從預設的 `0.0.0.0/0` 縮小至您的內部範圍。
- 使用 Identity-Aware Proxy (IAP) 通道、VPC 中的防禦主機或 VPN 存取叢集。此部署路徑不會佈建防禦主機。

執行 `terraform apply` 的機器也必須能存取私人控制層端點。模組的 Kubernetes 與 Helm 提供者會連線至此端點以安裝 Helm 版本。因此，僅從互動式 `kubectl` 工作階段存取並不足夠。請在 VPC 內或透過 IAP 或 VPN 執行 `terraform apply`。
{: .note }

## 防火牆組態

對於私人部署，請將 `allowed_ingress_cidrs`（預設為 `0.0.0.0/0`）縮小至必須存取遷移節點的 IP 範圍。

