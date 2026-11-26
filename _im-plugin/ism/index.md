---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "索引狀態管理"
nav_order: 40
has_children: true
redirect_from:
  - /im-plugin/ism/
has_toc: false
---

# 索引狀態管理

索引狀態管理 (Index State Management，ISM) 會依據索引的存在時間、大小或文件數量觸發，為您在索引上執行管理作業。您可以使用 ISM 處理時間序列資料所衍生的週期性工作：在索引達到特定大小時進行輪替、隨著索引存在時間增加而減少其副本數量、在離峰時段對其執行強制合併、為其建立快照，以及在不再需要時將其刪除。

例如，原則可以在 30 天後將索引移至 `read_only` 狀態、在 60 天後為其建立快照、在 90 天後將其刪除，並在索引每次變更狀態時傳送通知給您。

## 原則、狀態、動作與轉換

*原則*是描述如何管理索引的 JSON 文件。它是由三個部分組成的狀態機：

- *狀態*是受管理索引可能處於的狀況，例如 `hot`、`warm` 或 `delete`。索引在任一時間都只會處於一個狀態。
- *動作*是 ISM 在索引進入某個狀態時執行的作業，例如 `rollover`、`force_merge` 或 `snapshot`。動作會依照您定義的順序執行。
- *轉換*是將索引從一個狀態移至下一個狀態的條件，例如達到最低存在時間或文件數量。

原則可以定義任意數量的狀態、每個狀態中任意數量的動作，以及任兩個狀態之間的轉換，包括從某個狀態轉換至其本身。如需完整的原則結構，請參閱[原則]({{site.url}}{{site.baseurl}}/im-plugin/ism/policies/)。

將原則附加至索引後，ISM 會建立一個預設每 5 分鐘執行一次的工作。每次執行都會進行目前狀態的動作、評估轉換條件，並將索引移至下一個狀態。若要變更間隔，請參閱[設定]({{site.url}}{{site.baseurl}}/im-plugin/ism/settings/)。當叢集狀態為紅色時，ISM 不會執行工作。

ISM 使用 Job Scheduler 外掛程式執行其工作。若要檢視叢集上的工作，或調查停止執行的原則，請參閱[排程工作]({{site.url}}{{site.baseurl}}/tuning-your-cluster/scheduled-jobs/index/)。

## 將原則附加至新索引

在原則中加入 `ism_template` 物件，讓 ISM 將該原則附加至名稱符合其中任一模式的每個新索引。下列原則會附加至每個名稱以 `index_name-` 開頭的新建立索引：

```json
PUT _plugins/_ism/policies/example_policy
{
  "policy": {
    "description": "Example policy.",
    "default_state": "hot",
    "states": [
      {
        "name": "hot",
        "actions": [],
        "transitions": []
      }
    ],
    "ism_template": {
      "index_patterns": ["index_name-*"],
      "priority": 100
    }
  }
}
```
{% include copy-curl.html %}

索引模式不能包含下列任何字元：`:`、`"`、`+`、`/`、`\`、`|`、`?`、`#`、`>` 或 `<`。當有多個範本符合新索引的名稱時，ISM 會套用 `priority` 最高的範本。

如需完整範例，請參閱[包含 ISM 範本以自動輪替的範例原則]({{site.url}}{{site.baseurl}}/im-plugin/ism/policies-examples/#sample-policy-with-ism-template-for-auto-rollover)。

`ism_template` 僅適用於在其之後建立的索引。若要將原則附加至既有的索引，請參閱[受管理的索引]({{site.url}}{{site.baseurl}}/im-plugin/ism/managedindexes/)或[套用原則]({{site.url}}{{site.baseurl}}/im-plugin/index-operations/#applying-a-policy)。

透過索引範本附加原則的 `opendistro.index_state_management.policy_id` 索引設定已淘汰。請改用 `ism_template`。
{: .note}

## 本節內容

| 主題 | 說明 |
| :--- | :--- |
| [原則]({{site.url}}{{site.baseurl}}/im-plugin/ism/policies/) | 原則的結構、動作可執行的作業，以及完整的原則範例。 |
| [受管理的索引]({{site.url}}{{site.baseurl}}/im-plugin/ism/managedindexes/) | 變更、移除及重試管理索引的原則。 |
| [從快照還原 ISM]({{site.url}}{{site.baseurl}}/im-plugin/ism/restore/) | 還原 ISM 組態索引，讓每個受管理的索引繼續執行其原則。 |
| [ISM API]({{site.url}}{{site.baseurl}}/im-plugin/ism/api/) | 建立原則、附加及卸離原則，以及說明受管理索引的狀態。 |
| [ISM 錯誤預防]({{site.url}}{{site.baseurl}}/im-plugin/ism/error-prevention/index/) | 在動作執行前加以驗證，並解決驗證訊息。 |
| [設定]({{site.url}}{{site.baseurl}}/im-plugin/ism/settings/) | 控制工作間隔、歷程記錄及驗證的叢集設定。 |

## 相關文件

- [索引維護]({{site.url}}{{site.baseurl}}/im-plugin/index-maintenance/)
- [資料串流]({{site.url}}{{site.baseurl}}/im-plugin/data-streams/)
- [快照]({{site.url}}{{site.baseurl}}/tuning-your-cluster/availability-and-recovery/snapshots/index/)
- [索引管理安全性]({{site.url}}{{site.baseurl}}/im-plugin/security/)
