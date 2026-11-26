---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "遷移工作流程"
nav_order: 40
nav_exclude: false
has_children: true
has_toc: false
permalink: /migration-assistant/migration-phases/
redirect_from:
  - /migration-assistant/overview/migration-phases/
  - /migration-phases/
---

# 遷移工作流程

Migration Assistant 以工作流程為核心。您先選擇遷移模式並完成一次設定，接著執行試行，驗證結果，然後執行切換。

## 通用生命週期

大多數遷移都遵循相同的生命週期：

1. **評估**相容性、不支援的元件以及停機需求。
2. 在您的 Kubernetes 平台上**部署** Migration Assistant。
3. 依據您已安裝版本的範例**設定**工作流程。
4. 以小型允許清單**執行試行**。
5. **提交完整工作流程**，並透過 Workflow CLI 監控其進度。
6. 僅在完成驗證後**核准**設有關卡的轉換步驟。
7. **切換**至目標。
8. 僅在回復期限過後**移除基礎架構**。

## 情境 1：僅回填

最適合可容許短暫凍結寫入，或可暫停寫入並從外部佇列重新執行寫入的叢集。下圖顯示此工作流程：

```
Snapshot source → Migrate metadata → Backfill documents → Verify → Switch traffic
```

## 情境 2：僅擷取與重播

最適合資料量夠小、僅靠即時重播即可同步目標的情況，或您想對多個目標叢集重播流量以比較結果的情況。下圖顯示此工作流程：

```
Reroute traffic to capture proxy → Migrate metadata → Replay traffic → Verify → Switch traffic to target
```

## 情境 3：回填 + 擷取與重播（零停機）

先開始擷取，以免遺失任何寫入；接著透過回填移轉歷史資料；最後以重播讓目標追上即時進度。下圖顯示此工作流程：

```
Reroute traffic to capture proxy → Snapshot source → Migrate metadata → Backfill documents → Replay captured traffic → Verify → Switch traffic to target
```

## 階段概觀

下表說明遷移工作流程的各個階段。

| 階段 | 說明 | 指南 |
|:------|:------------|:------|
| [評估]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/assessment/) | 檢閱破壞性變更並規劃您的遷移 | 不限版本 |
| [將用戶端流量重新導向至擷取代理伺服器]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/reroute-source-to-proxy/) | 透過擷取代理伺服器路由流量以記錄寫入 | 僅限擷取與重播 |
| [遷移中繼資料]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/migrate-metadata/) | 傳輸索引設定、對應、範本和別名 | Workflow CLI |
| [回填]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/backfill/) | 使用以快照為基礎的重新編製索引（RFS）遷移文件 | Workflow CLI |
| [重播擷取的流量]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/replay-captured-traffic/) | 重播已記錄的流量，讓目標追上即時進度 | 僅限擷取與重播 |
| [將流量切換至目標]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/switch-traffic-to-target/) | 將用戶端從擷取代理伺服器重新導向至目標叢集 | 僅限擷取與重播 |
| [移除基礎架構]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/remove-migration-infrastructure/) | 移除 Migration Assistant 資源 | Helm、AWS CloudFormation 或 Terraform |

## 不會自動遷移的元件

Migration Assistant 不會自動遷移下列元件。您必須另外遷移這些元件：

- 安全性組態
- ISM 或 ILM 政策
- 資料匯入管線
- Dashboards 或 Kibana 已儲存物件
- 資料串流
- 叢集層級調校

## 後續步驟

如需詳細資訊，請參閱下列資源：

- 若尚未部署 Migration Assistant，請參閱[選擇您的部署方式]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/)。
- 若您需要設定並提交工作流程，請參閱 [Workflow CLI]({{site.url}}{{site.baseurl}}/migration-assistant/workflow-cli/)。
- 若您已知道來源與目標的組合，請參閱[操作手冊]({{site.url}}{{site.baseurl}}/migration-assistant/playbooks/)。

{% include migration-phase-navigation.html %}
