---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "拉取式匯入管理"
parent: Index APIs
nav_order: 80
has_children: true
has_toc: false
redirect_from:
  - /api-reference/document-apis/pull-based-ingestion-management/
---

# 拉取式匯入管理
**3.0 版推出**
{: .label .label-purple }

拉取式匯入（pull-based ingestion）管理 API 可控制索引如何從其[拉取式匯入]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/)來源取用資料。您可以停止及重新啟動匯入、重設分片讀取資料的起始位置，以及檢查每個分片輪詢器的狀態。

## 可用的 API

OpenSearch 支援下列拉取式匯入管理 API。

| API | 說明 |
| :--- | :--- |
| [暫停匯入]({{site.url}}{{site.baseurl}}/api-reference/index-apis/pause-ingestion/) | 針對一或多個索引中的所有分片，停止從來源取用資料。 |
| [繼續匯入]({{site.url}}{{site.baseurl}}/api-reference/index-apis/resume-ingestion/) | 重新開始取用資料，並可選擇從特定位移（offset）或時間戳記開始。 |
| [取得匯入狀態]({{site.url}}{{site.baseurl}}/api-reference/index-apis/get-ingestion-state/) | 傳回一或多個索引中每個分片目前的匯入狀態。 |
