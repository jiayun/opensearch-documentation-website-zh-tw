---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "為什麼選擇 Kubernetes？"
nav_order: 12
permalink: /migration-assistant/why-kubernetes/
redirect_from:
  - /migration-assistant/why-kubernetes-and-eks/
---

# 為什麼選擇 Kubernetes

Migration Assistant 是與平台無關的遷移工具，可在 Kubernetes 上執行，因此能在任何地方執行、容易重複執行與操作，並適合現代平台團隊。

Migration Assistant 遵循下列原則：

1. **只需宣告一次遷移**，寫在工作流程組態中，而不必手動串接長期存在的基礎架構。
2. **讓 Kubernetes 執行工作**，使遷移任務能像一般平台工作負載一樣建立、重試、擴展與清理。
3. **在生產環境使用受管理的 Kubernetes 路徑**，因為它會設定生產遷移所需的雲端服務與權限。

## Kubernetes 的優點

Kubernetes 作為平台層，讓 Migration Assistant 更可預期。在 Kubernetes 上執行 Migration Assistant 有下列優點：

- 可重複執行：組態或環境變更後，可以重新執行相同的工作流程。
- 短暫的遷移工作者：回補、重播、驗證與支援元件以 pod 執行，而不是以永久受管理的服務執行。
- 更好的失敗復原：Kubernetes 與 Argo Workflows 會重新啟動工作、保留狀態，並以一致的方式呈現失敗。
- 清楚分離關注點：您定義遷移，平台則管理 pod 排程、服務網路、記錄檔與資源生命週期。
- 可攜性：同一個遷移引擎可在任何生產環境 Kubernetes 平台上執行——自行管理的 Kubernetes，或 Amazon EKS、Google Kubernetes Engine (GKE) 等受管理服務——而不必綁定單一環境。

## 為什麼要為遷移部署基礎架構

生產遷移是長時間執行且具狀態的作業，需要持久的基礎架構。Migration Assistant 所部署的基礎架構，支援大規模搬移資料的需求：

- 檢查點與續跑：如果回補工作者在處理期間失敗，會從最後一個檢查點續跑，而不是從頭重新開始。
- 核准關卡：生產遷移需要在各階段之間由人員決策，例如在開始回補前驗證中繼資料，或在切換流量前確認文件數量。工作流程引擎會在這些關卡之間無限期保留狀態。
- 具協調的平行工作者：Reindex-from-Snapshot 會將工作分散到多個工作者。Kubernetes 會自動管理排程、擴展，以及重新啟動失敗的工作者。
- 持續的流量擷取：零停機遷移需要 Apache Kafka，在擷取代理與 Traffic Replayer 之間持續緩衝即時流量。為此用途，Apache Kafka 無法暫時執行。
- 內建可觀測性：遷移進行到第 4 天發生問題時，記錄檔、指標與工作流程狀態都可用於診斷，不需要額外設定。
- 可重複性：執行試點遷移所用的同一個 Helm 套件（chart）與工作流程組態，可以直接執行生產遷移，不需要手動重新設定。

對於可以接受從頭重新開始的小型資料集，較簡單的做法可能就足夠。對於有正常運作時間要求的生產遷移，基礎架構能把脆弱的手動流程變成可無人值守執行，並自動從失敗中復原的作業。

## 受管理的雲端路徑

在受管理雲端平台上進行生產部署時，特定供應商的部署路徑能提供最大價值，同時把平台專屬的設定降到最低。每條路徑提供的不只是在雲端執行 Kubernetes 的方式，也會為 Migration Assistant 建立可立即使用的作業環境。

### AWS 上的 Amazon EKS

在 AWS 上，Amazon EKS 路徑提供：

- Bootstrap 自動化：使用 bootstrap 指令碼部署到新的 VPC 或現有的 VPC。
- AWS 身分組態：會為需要存取 AWS 的服務帳戶設定 pod 身分。
- 私有映像檔支援：bootstrap 路徑可將映像檔與 chart 複製到私有 Amazon ECR，供隔離環境使用。
- 快照輔助功能：部署會提供預設的儲存貯體組態與快照角色組態。
- AWS 原生可觀測性：記錄檔、指標與 Amazon CloudWatch 儀表板已整合到部署中。
- 感知 AWS 的排程預設值：已為平台預先設定 Karpenter 節點集區，以及以 Amazon EBS 作為後端的儲存空間預設值。

如需詳細資訊，請參閱 [在 Amazon EKS 上部署]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploy-on-amazon-eks/)。

### GCP 上的 GKE

在 Google Cloud Platform (GCP) 上，GKE 路徑的 Terraform 模組提供下列元件：

- 叢集佈建：將 GKE Standard 叢集部署到新的 VPC 或現有的 VPC。
- GCP 身分組態：會為需要存取 GCP 的服務帳戶設定 Workload Identity Federation for GKE，因此 pod 不需長期金鑰即可通過驗證。
- 私有網路選項：來源、目標、快照與控制平面等連線，可使用 Private Service Connect、VPC 對等互連與 Private Google Access 設為私有。
- 快照輔助功能：此模組會佈建 Cloud Storage 儲存貯體，以及快照所需的存取繫結。
- 安全預設值：私有節點透過 Cloud NAT 進行對外存取，並可設定獲授權存取控制平面的 IP 範圍。

如需詳細資訊，請參閱 [在 Google Kubernetes Engine (GKE) 上部署]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploying-to-gke/)。

在 Amazon EKS 與 GKE 上，使用受管理的雲端路徑可減少建置支援基礎架構的時間，並增加可用於驗證遷移的時間。

## 其他 Kubernetes 平台

在下列情況使用另一個 Kubernetes 平台：

- 您的團隊已經在操作一套 Kubernetes 平台。
- 您的遷移不以受管理的雲端服務作為來源或目標。
- 您正在進行本機開發或評估。
- 您已經有自己的記錄、儲存空間、映像檔倉庫與工作負載身分模型。

所有選項都使用同一個遷移引擎。在受管理的雲端路徑上，工具會為您完成設定。在另一個 Kubernetes 平台上，您要自行設定平台整合。

## 相關文件

- 如果您要尋找較舊的 ECS 模型，請參閱 [經典版 Migration Assistant 文件]({{site.url}}{{site.baseurl}}/classic/migration-assistant/)。
