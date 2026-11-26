---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "疑難排解"
nav_order: 70
permalink: /migration-assistant/troubleshooting/
---

# Migration Assistant 疑難排解

首先，判斷問題是與部署、驗證還是工作流程執行有關。

下列命令有助於將問題分類：

```bash
console --version
console clusters connection-check
workflow status
workflow log all
kubectl get pods -n ma
```
{% include copy.html %}

## 平台健康狀態問題

如果平台健康狀態異常，請使用下列各節來診斷問題。

### Pod 無法啟動

若要檢查 Pod 失敗情形，請執行下列命令：

```bash
kubectl describe pod <POD_NAME> -n ma
kubectl logs <POD_NAME> -n ma
```
{% include copy.html %}

常見原因：

- 因為安裝 Helm 套件（chart）時未提供有效的 `images.*` 覆寫設定，導致映像檔拉取失敗。
- 缺少 Secret。
- 權限不足。
- 容量不足或 `StorageClass` 損壞導致 Pod 處於擱置狀態。

### Pod 處於擱置狀態

若要找出 Pod 處於擱置狀態的原因，請執行下列命令：

```bash
kubectl get events -n ma --sort-by='.lastTimestamp'
kubectl describe node <NODE_NAME>
```
{% include copy.html %}

在 Amazon Elastic Kubernetes Service (EKS) 上，Pod 處於擱置狀態可能表示您的節點群組或 Karpenter 組態不正確。在其他 Kubernetes 平台上，這通常發生於叢集沒有足夠的 CPU、記憶體或儲存空間時。

## 連線失敗

若要診斷連線問題，請從 Migration Console 執行下列命令：

```bash
console clusters connection-check
console clusters curl source /
console clusters curl target /
```
{% include copy.html %}

### 常見原因

以下是連線失敗的常見原因：

- 來源或目標安全性群組不允許來自 EKS 叢集的流量。
- 無法從叢集內部進行 DNS 解析。
- 來源或目標端點不正確。
- TLS 驗證失敗，且未針對自我簽署環境設定 `allowInsecure`。

從主控台 Pod 執行 DNS 測試：

```bash
kubectl exec -it migration-console-0 -n ma -- nslookup <CLUSTER_ENDPOINT>
```
{% include copy.html %}

## 驗證失敗

驗證問題通常會呈現為 `401`、`403`，或「從主控台進行的連線檢查已通過，但工作流程在稍後失敗」。

### 基本驗證

確認該 Secret 存在於 `ma` 命名空間中，且包含預期的金鑰：

```bash
kubectl get secret <SECRET_NAME> -n ma
kubectl get secret <SECRET_NAME> -n ma -o jsonpath='{.data}' | jq 'keys'
```
{% include copy.html %}

您的工作流程組態必須在 `authConfig.basic.secretName` 中參照該 Secret 名稱。

### 在 Amazon EKS 上使用 AWS Signature Version 4 進行驗證

在 EKS 上，解決方案堆疊會自動將 IAM 角色與主控台 Pod 及工作流程執行器 Pod 所使用的服務帳戶建立關聯。

驗證主控台 Pod 內部的身分：

```bash
kubectl exec -it migration-console-0 -n ma -- aws sts get-caller-identity
```
{% include copy.html %}

如果目標是啟用細微存取控制的 Amazon OpenSearch Service，請確保相關 IAM 角色在網域上已對應足夠的權限。

請針對 Amazon OpenSearch Service 網域使用 `es` 作為 AWS Signature Version 4 服務，並針對 Amazon OpenSearch Serverless NextGen 集合使用 `aoss`。
{: .note }

### 在其他 Kubernetes 上使用 AWS Signature Version 4 進行驗證

其他 Kubernetes 平台不會自動為 Migration Assistant 建立 AWS Pod 身分。您必須分別為這兩類 Pod 提供 AWS 認證資訊：

- 在 `migration-console-access-role` 服務帳戶下執行的 Migration Console Pod（`migration-console-0`），需要認證資訊才能執行主控台 CLI 命令。
- 在 `argo-workflow-executor` 服務帳戶下執行的 Argo 工作流程執行器 Pod，需要認證資訊才能執行實際的遷移步驟。

如果主控台可以通過驗證，但工作流程在稍後失敗，問題通常在於只有主控台 Pod 擁有認證資訊。

面向開發人員的本機 AWS 認證資訊掛載方式，並非適用於正式環境的認證資訊策略。
{: .warning }

### 服務帳戶名稱不符

主控台 Pod 並非在名為 `migration-console` 的服務帳戶下執行。Helm 套件（chart）使用的是 `migration-console-access-role`。

若要檢查服務帳戶或排解身分問題，請執行下列命令：

```bash
kubectl get serviceaccount -n ma
kubectl describe serviceaccount migration-console-access-role -n ma
kubectl describe serviceaccount argo-workflow-executor -n ma
```
{% include copy.html %}

### 細微存取控制：cluster:monitor/main 出現 403

如果驗證成功，但叢集在執行 `cluster:monitor/main` 等操作時傳回 `403`，表示已啟用細微存取控制 (FGAC)，且 Migration Assistant 身分在叢集內部沒有角色對應。驗證會在叢集邊界確認您的身分，而 FGAC 則控制該身分可以執行哪些操作。兩者都必須設定。

請使用 OpenSearch Security API 將 Migration Assistant 身分對應至 `all_access`（或權限範圍更特定的角色）。API 路徑會因引擎而異：

- **Elasticsearch 7.x**（Open Distro Security）：`/_opendistro/_security/api/rolesmapping/<role>`
- **OpenSearch 1.x 及更新版本**（Security 外掛程式）：`/_plugins/_security/api/rolesmapping/<role>`

針對內部帳戶請使用 `users`，而針對由驗證層傳遞的身分（例如 LDAP 或 SAML 群組，或在使用 AWS Signature Version 4 驗證時的 IAM 角色 ARN）請使用 `backend_roles`。

針對 Elasticsearch 7.x，請執行下列命令：

```bash
curl -u <admin-user>:<admin-pass> \
  -H 'Content-Type: application/json' \
  -X PUT "https://<cluster>/_opendistro/_security/api/rolesmapping/all_access" \
  -d '{ "backend_roles": ["<identity>"] }'
```
{% include copy.html %}

針對 OpenSearch 1.x 及更新版本，請執行下列命令：

```bash
curl -u <admin-user>:<admin-pass> \
  -H 'Content-Type: application/json' \
  -X PUT "https://<cluster>/_plugins/_security/api/rolesmapping/all_access" \
  -d '{ "backend_roles": ["<identity>"] }'
```
{% include copy.html %}

在僅接受 IAM 驗證（無管理員密碼）的 AWS 受管網域上，您可以透過 `aws opensearch update-domain-config --advanced-security-options` 暫時將 Migration Assistant IAM 角色設為 `MasterUserARN` 來對應角色，然後在遷移完成後降低權限。

### 雙向 TLS 注意事項

並非所有版本都支援雙向 TLS (mTLS)。在使用前，請先確認您的特定版本與 mTLS 的相容性。主要支援的驗證方法為基本驗證與 AWS Signature Version 4。

## 工作流程失敗

若要診斷工作流程失敗，請執行下列命令：

```bash
workflow status
workflow log all
workflow log all --follow
```
{% include copy.html %}

### 工作流程已存在

`workflow submit` 命令會自動停止並取代同名的現有工作流程，因此這很少會阻礙您的作業。如果您在部分失敗後發現有殘留的自訂資源定義 (CRD)，請使用 `workflow reset`，而不要直接刪除 Argo 工作流程：

```bash
workflow reset           # interactive list and prompt
workflow reset --all     # remove everything (capture proxies are protected)
```
{% include copy.html %}

請避免使用 `kubectl delete workflow ...`。這會繞過遷移 CRD 生命週期，並可能留下孤立的 Apache Kafka 持續性磁碟區要求 (PVC) 或擱置中的指派項目。
{: .warning }

### 核准關卡阻擋進度

若要檢視並核准擱置中的關卡，請開啟互動式 UI：

```bash
workflow manage
```
{% include copy.html %}

或者，直接核准該步驟：

```bash
workflow approve step <STEP_NAME>
```
{% include copy.html %}

## 快照建立失敗

對於 Elasticsearch 來源而言，最常見的原因是缺少 `repository-s3` 外掛程式。

若要確認已安裝 repository-s3 外掛程式，請執行下列命令：

```bash
curl http://<SOURCE_HOST>:9200/_cat/plugins?v
```
{% include copy.html %}

此外，請確認下列設定：

- 來源叢集可以寫入快照儲存貯體。
- 儲存庫已正確註冊。
- 儲存貯體區域與路徑與工作流程組態相符。

## 中繼資料遷移失敗

中繼資料遷移失敗的常見原因包括：

- 跨主要版本的不相容對應。
- Elasticsearch 6.x 多類型對應不相容。
- 目標設定遭到較新版本拒絕。

請先使用前導允許清單，讓這些失敗僅出現在一小部分資料中，而非整個叢集。

## 文件回填效能問題

如果回填速度緩慢或不穩定，請確認下列設定：

- 目標叢集的匯入容量。
- 目標上的可用磁碟空間。
- RFS 工作節點副本數量。
- 大型文件的 Pod 記憶體限制。

由於 RFS 會從快照讀取資料，因此增加工作節點不會增加來源叢集的負載。額外的工作節點會增加目標叢集的寫入壓力。

## 回填期間的個別文件失敗

即使回填本身正常執行，個別文件仍可能因對應或剖析錯誤等問題而無法送達目標。如需詳細資訊，請參閱 [追蹤與修復失敗的文件]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/tracking-failed-documents/)。

## 缺少主控台或工作流程命令

部分主控台映像檔會將二進位檔安裝在 `/.venv/bin` 下。如果找不到命令，請手動新增該路徑：

```bash
export PATH="/.venv/bin:$PATH"
/.venv/bin/console --version
/.venv/bin/workflow configure sample
```
{% include copy.html %}

## 其他除錯資訊

回報問題時，請收集下列命令的輸出：

- `console --version`
- `workflow status`
- `workflow log all`
- `kubectl describe pods -n ma`
- 來源與目標版本號碼
- 實際使用的驗證模式

建立 [GitHub issue](https://github.com/opensearch-project/opensearch-migrations/issues) 時，請指明您執行的部署路徑（Amazon EKS、GKE 或其他 Kubernetes 平台）。部署類型會影響身分與平台問題的根本原因。
