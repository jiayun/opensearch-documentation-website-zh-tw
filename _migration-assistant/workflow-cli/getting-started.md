---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "使用 Workflow CLI"
nav_order: 1
parent: Workflow CLI
permalink: /migration-assistant/workflow-cli/getting-started/
---

# 使用 Workflow CLI

若要執行您的第一次遷移，請載入適用於您版本的結構描述（schema）、驗證連線能力、執行小型試點遷移，然後執行完整的工作流程。

## 先決條件

在開始之前，請確保您已符合下列先決條件：

- Migration Assistant 已部署在 Kubernetes、Amazon EKS 或 Google Kubernetes Engine (GKE) 上。
- 從該叢集可以連線至來源與目標叢集。
- 如果您計畫執行回填（backfill），快照儲存空間已準備就緒。
- 您已在 `ma` 命名空間中建立所有必要的基本驗證密鑰（secret）。

## 步驟 1：存取 Migration Console

若要在 Migration Console pod 中開啟 shell，請執行下列命令：

```bash
kubectl exec -it migration-console-0 -n ma -- /bin/bash
```
{% include copy.html %}

本指南使用預設的 Migration Assistant 命名空間 `ma`。如果您將 Migration Assistant 安裝至不同的命名空間（搭配啟動程序指令碼使用 `--namespace <name>` 或使用 `helm install -n <name>`），請在所有命令中將 `ma` 替換為您的命名空間。
如果您在新的 shell 中使用代管雲端叢集，請先重新整理您的 `kubeconfig`。

在 Amazon Elastic Kubernetes Service (EKS) 上，請執行下列命令：

```bash
aws eks update-kubeconfig --region <REGION> --name migration-eks-cluster-<STAGE>-<REGION>
```
{% include copy.html %}

在 Google Kubernetes Engine (GKE) 上，請執行下列命令：

```bash
gcloud container clusters get-credentials $(terraform output -raw cluster_name) \
  --region $(terraform output -raw cluster_location) --project <PROJECT_ID>
```
{% include copy.html %}

## 步驟 2：確認已安裝的版本

由於工作流程結構描述可能會隨發行版本而異，請先確認已安裝的版本：

```bash
console --version
```
{% include copy.html %}

## 步驟 3：載入與版本相符的範例

`sample --load` 命令會讀取主控台 pod 中所安裝 Migration Assistant 發行版本的工作流程結構描述（`/root/.workflowUser.schema.json`），並寫入具有該發行版本正確欄位結構的起始組態。您將在下一步填入實際值。若要載入範例，請執行下列命令：

```bash
workflow configure sample --load
```
{% include copy.html %}

## 步驟 4：編輯工作流程組態

若要編輯工作流程組態，請執行下列命令：

```bash
workflow configure edit
```
{% include copy.html %}

此命令會在您的終端機編輯器中開啟工作流程組態檔（`$EDITOR`，預設為 `vi`）。當您儲存並結束時，CLI 會根據工作流程結構描述驗證 YAML，並提示您修正任何錯誤。

下表說明要編輯的欄位。

| 欄位 | 說明 |
|:------|:------------|
| `sourceClusters.<name>.endpoint` | 來源叢集 URL（例如 `https://my-es-cluster:9200`）。 |
| `sourceClusters.<name>.version` | 引擎與版本字串（例如 `ES 7.10.2`、`OS 2.11.0` 或 `SOLR 8.11.2`）。 |
| `sourceClusters.<name>.authConfig` | 驗證方法：`basic`（搭配 `secretName`）或 `sigv4`（搭配 `region` 與 `service` 的 AWS Signature Version 4）。 |
| `targetClusters.<name>.endpoint` | 目標叢集 URL（必要）。 |
| `targetClusters.<name>.authConfig` | 目標的驗證方法（選項與來源相同）。 |
| `sourceClusters.<name>.snapshotInfo` | 物件儲存空間（例如 Amazon S3 或 Google Cloud Storage）中的快照儲存庫與快照組態（回填時為必要）。 |

遷移模式取決於 YAML 檔案中包含哪些頂層組態區段：

- **僅回填（Backfill only）**：新增 `snapshotMigrationConfigs` 區段。請勿新增 `traffic` 區段。
- **僅擷取與重播（Capture and Replay only）**：新增包含 `proxies` 與 `replayers` 的 `traffic` 區段。請勿新增 `snapshotMigrationConfigs` 區段。
- **兩者皆有（零停機時間）**：同時新增 `snapshotMigrationConfigs` 與 `traffic` 區段。

僅回填遷移的最低必要欄位為 `sourceClusters`（包含 `version` 與 `snapshotInfo`）、`targetClusters`（包含 `endpoint`）以及 `snapshotMigrationConfigs`（包含 `fromSource`、`toTarget` 與 `perSnapshotConfig`）。
{: .note }

如需所有可用欄位、其類型、預設值與說明的互動式參考資料，請參閱 [Migration Assistant 結構描述檢視器](https://opensearch-project.github.io/opensearch-migrations/)。如需完整的組態範例，請參閱[操作手冊（Playbooks）]({{site.url}}{{site.baseurl}}/migration-assistant/playbooks/)。

## 步驟 5（選用）：建立驗證密鑰

如果您的來源或目標需要基本驗證，請為認證資訊建立 Kubernetes 密鑰。若要建立來源認證資訊密鑰，請執行下列命令：

```bash
kubectl create secret generic source-credentials \
  --from-literal=username=<SOURCE_USER> \
  --from-literal=password=<SOURCE_PASSWORD> \
  -n ma
```
{% include copy.html %}

若要建立目標認證資訊密鑰，請執行下列命令：

```bash
kubectl create secret generic target-credentials \
  --from-literal=username=<TARGET_USER> \
  --from-literal=password=<TARGET_PASSWORD> \
  -n ma
```
{% include copy.html %}

請在工作流程組態的 `authConfig.basic.secretName` 中參照這些密鑰名稱。

## 步驟 6：驗證連線能力

若要驗證 Migration Console 是否能連線至來源與目標叢集，請執行下列命令：

```bash
console clusters connection-check
```
{% include copy.html %}

預設情況下，此命令會同時驗證來源與目標叢集。若要驗證單一叢集，請執行下列其中一個命令：

```bash
console clusters connection-check --cluster source
console clusters connection-check --cluster target
```
{% include copy.html %}

若要進行直接 API 驗證，請執行下列命令：

```bash
console clusters curl source /
console clusters curl target /
```
{% include copy.html %}

路徑為位置引數，不需要 `--` 分隔符號。針對寫入操作，請加上 `-X POST --json '{...}'`。

如果任何連線能力驗證失敗，請先解決連線或驗證問題，再繼續進行下一步。

## 步驟 7（選用）：驗證 AWS 身分

此步驟僅適用於來源或目標叢集使用 AWS Signature Version 4 驗證的情況，例如 Amazon OpenSearch Service 或 Amazon OpenSearch Serverless NextGen。由於此需求來自來源或目標叢集，因此無論部署平台為何皆適用。

向 pod 提供 AWS 認證資訊的方法取決於部署平台：

- Amazon EKS：系統會自動設定 Pod 身分。請從主控台 pod 驗證其是否正常運作。
- 其他平台（包括其他 Kubernetes 發行版與 Google Kubernetes Engine (GKE)）：系統不會自動佈建 AWS pod 身分。請確保主控台 pod 與工作流程執行器 pod 皆可取得 AWS 認證資訊。請注意，GKE Workload Identity 會授予對 GCP 服務（例如 Cloud Storage）的存取權，但不會提供存取 AWS Signature Version 4 叢集所需的認證資訊。

若要從主控台 pod 驗證您的 AWS 身分，請執行下列命令：

```bash
aws sts get-caller-identity
```
{% include copy.html %}

如果身分驗證失敗，或是 `console clusters connection-check` 成功但工作流程稍後因 401 或 403 錯誤而失敗，請先解決驗證問題，再繼續進行下一步。此錯誤通常發生在只有主控台 pod 包含必要認證資訊，而工作流程執行器 pod 卻沒有該認證資訊時。
{: .warning }

## 步驟 8：執行試點遷移

在嘗試完整遷移之前，請先使用小型允許清單或具代表性的子集，以便及早識別對應問題、驗證問題與吞吐量問題。若要提交試點工作流程，請執行下列命令：

```bash
workflow submit
```
{% include copy.html %}

若要監控進度並核准任何設有把關條件的步驟，請執行下列命令：

```bash
workflow manage
```
{% include copy.html %}

## 步驟 9：驗證試點遷移

在擴大範圍之前，請執行下列命令以驗證目標上的文件數量與基本行為：

```bash
console clusters cat-indices
console clusters curl target /<index>/_count
console clusters curl target "/<index>/_search?size=5&pretty"
```
{% include copy.html %}

如果您正在遷移具有即時流量的應用程式，請針對目標驗證具代表性的查詢。

## 步驟 10：執行完整遷移

在試點遷移成功之後，請將組態擴大至完整的索引集，並執行下列命令以再次提交工作流程：

```bash
workflow configure edit
workflow submit
workflow manage
```
{% include copy.html %}

## 疑難排解失敗問題

如果工作流程步驟失敗，請使用下列命令來檢查記錄檔：

```bash
workflow status
workflow log all
workflow log all --follow
```
{% include copy.html %}

如果您需要修正組態並重新提交，請執行下列命令：

```bash
workflow configure edit
workflow submit
```
{% include copy.html %}

`workflow submit` 命令會自動停止並取代同名的現有工作流程，因此在兩次執行之間不需要手動移除。

如果先前的執行留下了孤立的遷移自訂資源定義（CRD）（例如在部分失敗或手動執行 `kubectl delete` 之後），請使用 `workflow reset`，而不要直接刪除 Argo 工作流程：

```bash
workflow reset                  # interactive — lists CRDs and prompts before delete
workflow reset migration-foo    # delete a specific resource by name
workflow reset --all            # delete everything (capture proxies are protected — add --include-proxies to also remove them)
workflow reset --all --delete-storage   # also remove Kafka PVCs
```
{% include copy.html %}

## 快速命令序列

下列命令總結從存取主控台到提交的完整工作流程：

```bash
kubectl exec -it migration-console-0 -n ma -- /bin/bash
console --version
workflow configure sample --load
workflow configure edit
console clusters connection-check
workflow submit
workflow manage
```
{% include copy.html %}

## 下一步

如需詳細資訊，請參閱下列資源：

- 如果您需要經過實務規劃的遷移路徑，請使用[操作手冊]({{site.url}}{{site.baseurl}}/migration-assistant/playbooks/)。
- 如果連線能力、驗證或工作流程步驟失敗，請閱讀[疑難排解]({{site.url}}{{site.baseurl}}/migration-assistant/troubleshooting/)。
