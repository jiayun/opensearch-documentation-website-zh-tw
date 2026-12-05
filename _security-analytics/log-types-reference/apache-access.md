---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: Apache Access
parent: Supported log types
nav_order: 25
---

# Apache Access 記錄檔類型

`apache_access` 記錄檔類型會記錄來自 Apache HTTP Server 記錄檔的事件。此記錄檔類型的預先封裝偵測規則，會偵測 Apache HTTP Server 在工作程序因區段錯誤 (segmentation fault) 而當機，或遇到執行緒錯誤時所寫入的訊息。

此記錄檔類型不包含任何 `raw_field` 或 `ecs` 對應。其預先封裝的規則會比對記錄檔文件中任何位置的關鍵字，因此當您為此記錄檔類型建立偵測器時，不需要對應任何欄位。

若要在 OpenSearch Dashboards 中檢視此記錄檔類型的規則，請開啟該記錄檔類型的詳細資料頁面，然後選取 **Detection rules** 索引標籤。如需更多資訊，請參閱[使用記錄檔類型]({{site.url}}{{site.baseurl}}/security-analytics/sec-analytics-config/log-types/)。
