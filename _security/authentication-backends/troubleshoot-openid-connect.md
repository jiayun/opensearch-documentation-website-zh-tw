---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "OpenID Connect 疑難排解"
parent: OpenID Connect
grand_parent: Authentication backends
nav_order: 10
redirect_from:
  - /troubleshoot/openid-connect/
---

# OpenID Connect 疑難排解

請使用下列疑難排解步驟，解決以 OpenID Connect 搭配 Security 外掛程式進行 OpenSearch 驗證時的問題。


---

#### 目錄
- TOC
{:toc}


---

## 將記錄層級設為 debug

若要協助排解 OpenID Connect 問題，請在 OpenSearch 上將記錄層級設為 `debug`。在 `config/log4j2.properties` 中加入下列幾行，然後重新啟動節點：

```
logger.securityjwt.name = org.opensearch.security.auth.http.jwt
logger.securityjwt.level = debug
```

此設定會將大量有用資訊輸出到記錄檔。如果這些資訊仍不足，您也可以將記錄層級設為 `trace`。

在 `trace` 層級，`org.opensearch.security.auth.http.jwt` 記錄器可能會將權杖寫入記錄檔。任何能讀取該記錄的人，都可以使用尚未過期的權杖，以該權杖所屬使用者的身分進行驗證。排解完成後，請還原先前的記錄層級，並限制對含有權杖之記錄檔的存取。
{: .warning}

## 檢查 ID 權杖中的宣告

若要檢查 OpenSearch 從 ID 權杖擷取的使用者名稱與後端角色，請在 `Authorization` 標頭中將權杖傳送至 [驗證資訊 API]({{site.url}}{{site.baseurl}}/security/api/authentication/auth-info/)：

```bash
curl -X GET "https://localhost:9200/_plugins/_security/authinfo?pretty" \
  -H "Authorization: Bearer <id_token>"
```
{% include copy.html %}

`user_name` 欄位包含在 `subject_key` 中設定之宣告的值，`backend_roles` 欄位包含在 `roles_key` 中設定之宣告的值。`custom_attribute_names` 欄位會列出權杖中每個宣告的名稱，並以 `attr.jwt.` 作為前置字串。巢狀於物件中的宣告會以點號路徑顯示，例如 `attr.jwt.realm_access.roles`。回應不包含宣告值。

下列範例回應來自包含六個宣告的權杖：

```json
{
  "user" : "User [name=jdoe, backend_roles=[analyst, viewer], requestedTenant=null]",
  "user_name" : "jdoe",
  "user_requested_tenant" : null,
  "remote_address" : "203.0.113.10:58918",
  "backend_roles" : [
    "analyst",
    "viewer"
  ],
  "custom_attribute_names" : [
    "attr.jwt.preferred_username",
    "attr.jwt.roles",
    "attr.jwt.sub",
    "attr.jwt.exp",
    "attr.jwt.iat",
    "attr.jwt.email"
  ],
  "roles" : [ ],
  "tenants" : {
    "jdoe" : true
  },
  "principal" : null,
  "peer_certificates" : "0",
  "sso_logout_url" : null
}
```

如果 API 傳回 `401 Unauthorized` 狀態碼，或回應顯示不同的使用者，表示 OpenSearch 未接受該權杖。若要找出原因，請檢查 OpenSearch 記錄檔。

若要檢視宣告值，請在本機解碼權杖承載內容 (payload)。ID 權杖是 JSON Web Token (JWT)，由句點分隔的三個 Base64URL 編碼部分組成。第二部分包含宣告。

請勿將權杖貼到第三方網站，例如線上 JWT 解碼器。任何持有尚未過期權杖的人，都可以用它存取您的叢集。
{: .warning}


## "Failed when trying to obtain the endpoints from your IdP"

此錯誤表示 Security 外掛程式無法連線到您 IdP 的中繼資料端點。請在 `opensearch_dashboards.yml` 中檢查下列設定：

```
opensearch_security.openid.connect_url: "http://keycloak.example.com:8080/realms/master/.well-known/openid-configuration"
```

如果此錯誤發生在 OpenSearch 上，請檢查 `config.yml` 中的下列設定：

```yml
openid_auth_domain:
  http_enabled: true
  order: 1
  http_authenticator:
    type: "openid"
    ...
    config:
      openid_connect_url: http://keycloak.example.com:8080/realms/master/.well-known/openid-configuration
    ...
```

<!-- vale off -->
## "ValidationError: child 'opensearch_security' fails"
<!-- vale on -->

這表示缺少一或多項 OpenSearch Dashboards 組態設定。

請檢查 `opensearch_dashboards.yml`，並確認您已設定下列最小組態：

```yml
opensearch_security.openid.connect_url: "..."
opensearch_security.openid.client_id: "..."
opensearch_security.openid.client_secret: "..."
```


<!-- vale off -->
## "Authentication failed. Please provide a new token."
<!-- vale on -->

此錯誤可能有數個根本原因。


### 殘留的 Cookie 或快取的認證資訊

請刪除所有瀏覽器快取資料，或在無痕瀏覽視窗中再試一次。


### 錯誤的 client secret

若要以存取權杖交換身分權杖，大多數 IdP 會要求您提供 client secret。請檢查 `opensearch_dashboards.yml` 中的 client secret 是否與您 IdP 組態的 client secret 相符：

```
opensearch_security.openid.client_secret: "..."
```


### "Failed to get subject from JWT claims"

此錯誤會記錄在 OpenSearch 上，表示無法從 ID 權杖擷取使用者名稱。請確認下列設定與您的 IdP 所核發 JWT 中的宣告相符：

```
openid_auth_domain:
  http_enabled: true
  order: 1
  http_authenticator:
    type: "openid"
    ...
    config:
      subject_key: <subject key>
    ...
```

### "Failed to get roles from JWT claims with roles_key"

此錯誤表示您在 `config.yml` 中設定的角色索引鍵，不存在於 IdP 所核發的 JWT 中。請確認下列設定與您的 IdP 所核發 JWT 中的宣告相符：

```
openid_auth_domain:
  http_enabled: true
  order: 1
  http_authenticator:
    type: "openid"
    ...
    config:
      roles_key: <roles key>
    ...
```
