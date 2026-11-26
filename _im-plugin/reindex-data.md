---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "重新編製索引資料"
nav_order: 22
redirect_from:
  - /im-plugin/reindex-data/index/
---

# 重新編製索引資料

部分變更無法直接在索引上進行。若不重建索引，您就無法變更現有欄位的類型、從對應中移除欄位，或變更主要分片的數量。重新編製索引會將文件從一或多個來源索引複製到具有您所需組態的目的地索引。因此，您無須匯出資料再重新載入，即可進行這些變更。

您也可以透過重新編製索引，將多個索引合併為一個、依查詢分割一個索引、對已儲存的文件套用資料匯入管線，或在叢集之間移動資料。

重新編製索引會從來源索引的 `_source` 欄位讀取每份文件，並依目的地索引的對應與設定，將文件編製索引至目的地索引。這會帶來兩項影響：

- 來源索引必須啟用 `_source`。任何 `stored_fields` 組態都會被忽略。
- 目的地索引不會繼承來源索引的對應與設定。若目的地索引不存在，OpenSearch 會依據最先複製的文件推斷動態對應來建立它，而這通常不是您想要的結果。請在開始之前，以您所需的對應與設定建立目的地索引。

重新編製大型索引的 I/O 成本很高，並可能拖慢叢集上的搜尋速度。請在複製期間將目的地索引的 `number_of_replicas` 設為 `0`，並在完成後還原，同時考慮對此操作進行節流。如需詳細資訊，請參閱[效能最佳化]({{site.url}}{{site.baseurl}}/api-reference/document-apis/reindex/#performance-optimization)。
{: .note}

## 重新編製索引

最簡單的重新編製索引請求只需指定來源與目的地。建立來源索引並在其中新增一份文件：

```json
POST my-source-index/_doc?refresh=true
{
  "title": "Spirited Away"
}
```
{% include copy-curl.html %}

接著將文件複製到目的地索引：

```json
POST _reindex
{
  "source": {
    "index": "my-source-index"
  },
  "dest": {
    "index": "my-destination-index"
  }
}
```
{% include copy-curl.html %}

預設情況下，請求會執行至完成，並傳回已複製文件的摘要。若要在背景執行，請將 `wait_for_completion` 設為 `false`；回應會包含一個工作 ID。您可以將此 ID 傳遞給 [Tasks API]({{site.url}}{{site.baseurl}}/api-reference/tasks/) 以檢查進度，或用來[設定通知]({{site.url}}{{site.baseurl}}/im-plugin/notifications-settings/)。

[Reindex Documents API]({{site.url}}{{site.baseurl}}/api-reference/document-apis/reindex/) 說明了重新編製索引請求的其他功能，包括下列各項：

- 複製由查詢選取的部分文件
- 將多個來源索引合併至單一目的地
- 從遠端叢集重新編製索引
- 略過目的地中已存在的文件
- 在複製期間使用指令碼或資料匯入管線轉換文件
- 將操作切片以平行執行

## 在 OpenSearch Dashboards 中重新編製索引資料

若要前往 **Index Management** 頁面，請在頂端選單中前往 **Management > Index Management**。

下圖顯示重新編製索引表單。

![重新編製索引表單]({{site.url}}{{site.baseurl}}/images/admin-ui-index/reindex-form.png)

若要重新編製索引，請依照下列步驟操作：

1. 您可以選擇先[建立目的地索引]({{site.url}}{{site.baseurl}}/im-plugin/index-operations/#creating-an-index-1)。您也可以在下列步驟中建立目的地索引，並從來源索引匯入設定與對應。
1. 在 **Index Management** 中，選取 **Indexes**。
1. 選取 **Actions**，然後選取 **Reindex**。
1. 在 **Configure source index** 中，選取要從中複製的索引、別名或資料串流。
1. 在 **Specify a reindex option** 中，選取 **Reindex all documents** 或 **Reindex a subset of documents**。
1. 若您要重新編製部分文件的索引，請在 **Query expression** 中輸入[查詢]({{site.url}}{{site.baseurl}}/query-dsl/)，以選取要複製的文件。例如，下列查詢會選取 `timestamp` 為 2024 年 1 月 1 日當天或之後的文件：

   ```json
   {
     "bool": {
       "filter": [
         { "range": { "timestamp": { "gte": "2024-01-01" }}}
       ]
     }
   }
   ```
   {% include copy.html %}

1. 在 **Configure destination index** 中，選取目的地。若要在此建立目的地索引，請選取 **Create index**、輸入名稱、視需要選取別名，然後選取 **Import settings and mappings**，並選取來源索引以複製其組態。您可以在 **Index mapping** 中為目的地新增欄位。
1. 您可以選擇展開 **Advanced settings**，並設定下列任一選項：

   - 若要略過 ID 已存在於目的地中的文件，請選取 **Reindex only unique documents**。
   - 若要避免版本衝突中止操作，請在 **Version conflicts** 中選取 **Ignore conflicts during reindexing**。
   - 若要將操作分割為平行的子工作，請選取 **Slice this reindexing operation**。
   - 若要在寫入每份文件之前對其套用[資料匯入管線]({{site.url}}{{site.baseurl}}/ingest-pipelines/)，請在 **Transform with ingest pipeline** 中選取該管線。
   - 若要接收操作結果的通知，請選取 **Send additional notifications**。如需詳細資訊，請參閱[傳送額外通知]({{site.url}}{{site.baseurl}}/im-plugin/notifications-settings/#sending-additional-notifications)。

1. 選取 **Reindex**。

重新編製索引可能需要很長的時間。若要追蹤其進度，請參閱[檢查長時間執行操作的狀態]({{site.url}}{{site.baseurl}}/im-plugin/index-maintenance/#checking-the-status-of-long-running-operations)。

來源與目的地必須不同。將索引重新編製至其本身的請求會遭到拒絕；若要直接更新文件，請使用 [Update By Query]({{site.url}}{{site.baseurl}}/api-reference/document-apis/update-by-query/)。
{: .note}

## 相關文件

- [Reindex Documents API]({{site.url}}{{site.baseurl}}/api-reference/document-apis/reindex/)
- [Update By Query]({{site.url}}{{site.baseurl}}/api-reference/document-apis/update-by-query/)
- [索引編解碼器]({{site.url}}{{site.baseurl}}/im-plugin/index-codecs/#reindexing)
- [長時間執行操作通知]({{site.url}}{{site.baseurl}}/im-plugin/notifications-settings/)
