---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "角色對應 API"
parent: Security APIs
nav_order: 50
has_children: true
has_toc: false
redirect_from:
  - /security/api/role-mappings/
---

# 角色對應 API

角色對應 API 會將使用者、後端角色與主機對應到安全性角色。

OpenSearch 支援下列角色對應 API。

| API | 說明 |
| :--- | :--- |
| [建立或更新角色對應 API]({{site.url}}{{site.baseurl}}/security/api/role-mappings/create-role-mapping/) | 建立或取代單一角色或多個角色的對應。|
| [修補角色對應 API]({{site.url}}{{site.baseurl}}/security/api/role-mappings/patch-role-mappings/) | 更新單一角色對應的個別屬性，或在單次呼叫中建立、更新或刪除多個角色對應。|
| [取得角色對應 API]({{site.url}}{{site.baseurl}}/security/api/role-mappings/get-role-mappings/) | 擷取單一角色的對應，或所有角色對應。|
| [刪除角色對應 API]({{site.url}}{{site.baseurl}}/security/api/role-mappings/delete-role-mapping/) | 刪除指定的角色對應。|
