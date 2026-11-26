---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "將用戶端流量重新導向至擷取代理伺服器"
nav_order: 30
parent: Migration workflows
permalink: /migration-assistant/migration-phases/reroute-source-to-proxy/
---

# 將用戶端流量重新導向至擷取代理伺服器

以下資訊僅適用於使用 Capture and Replay（擷取與重播）的零停機遷移。
{: .note }

如果您想保留遷移期間發生的寫入，必須在快照回填之前開始擷取。

## 工作流程建立的資源

當您的工作流程包含 `traffic.proxies` 區段時，Migration Assistant 會建立：

- 擷取代理伺服器 Pod。
- 位於這些 Pod 前端的 Kubernetes Service 資源。
- Apache Kafka 組態，讓擷取的流量可在稍後重播。

用戶端流量會傳送至代理伺服器的 Kubernetes Service。代理伺服器會將請求轉送至來源叢集，並將請求記錄下來以供稍後重播。

## 代理伺服器在各平台上的公開方式

遷移引擎在每個平台上都相同。實際的差異在於代理伺服器的 Kubernetes Service 如何公開，以及如何整合至您的環境：

- 在 Amazon Elastic Kubernetes Service（EKS）上，可使用 AWS 負載平衡器佈建 Kubernetes Service，而啟動程序會自動完成周邊的 AWS 平台組態。
- 在 Google Kubernetes Engine（GKE）上，Service 預設會加上註解以使用內部（VPC 本機）負載平衡器，因此代理伺服器的輸入流量不會暴露於公用網際網路。如需詳細資訊，請參閱 [GKE 上的私人網路]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/private-networking-on-gke/)。
- 在自行管理或其他 Kubernetes 平台上，您需要提供將用戶端路由至代理伺服器 Kubernetes Service 的網路模式。

## 在工作流程中設定代理伺服器

請一律從目前的範例開始：

```bash
workflow configure sample --load
workflow configure edit
```
{% include copy.html %}

在代理伺服器組態中，重要的欄位包括：

- `listenPort`
- `podReplicas`
- `internetFacing`，用於您需要外部（公用）公開而非平台預設值的情況。在 GKE 上，代理伺服器預設為內部，因此請不要設定 `internetFacing`，以維持私人狀態。
- `tls`
- `setHeader`

## TLS 行為

代理伺服器預設為安全連線。如果您未明確設定 TLS，工作流程會為代理伺服器佈建自我簽署憑證。

如果您刻意要使用純文字 HTTP，請將代理伺服器的 TLS 模式設定為 `plaintext`。

## 主機與標頭覆寫

如果您的來源使用以主機為基礎的路由，請在代理伺服器組態中新增靜態標頭。

請使用 `setHeader` 欄位，並以 `Header-Name: value` 格式提供項目，例如：

```json
{
  "setHeader": ["Host: source.example.com"]
}
```
{% include copy.html %}

## 找出代理伺服器端點

提交工作流程後，請檢查 `ma` 命名空間中的 Service，並找出為代理伺服器建立的 Service：

```bash
kubectl get svc -n ma
```
{% include copy.html %}

接著，更新您的應用程式、DNS 或負載平衡器，將流量傳送至該代理伺服器端點，而不是直接傳送至來源。

## 繼續之前先驗證擷取

在繼續進行中繼資料遷移與回填之前，請確認：

- 代理伺服器 Pod 正在執行。
- Kubernetes Service 可以連線。
- 應用程式流量正透過代理伺服器傳輸。
- 工作流程顯示流量元件狀態良好。

實用的命令：

```bash
workflow status
workflow manage
```
{% include copy.html %}

## 後續步驟

擷取開始運作後，請在執行下列步驟時，持續讓流量通過代理伺服器：

1. 遷移中繼資料
2. 回填歷史文件
3. 重播擷取的流量，讓目標追上進度

{% include migration-phase-navigation.html %}
