---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "HTTP 基本驗證"
parent: Authentication backends
nav_order: 46
redirect_from:
---


# HTTP 基本驗證

HTTP 基本驗證提供簡單的挑戰與回應流程，讓您以使用者名稱和密碼登入，以存取 OpenSearch 及其資源。您可以在組態的 `http_authenticator` 區段中，將 `type` 指定為 `basic` 來啟用 HTTP 基本驗證，如下列範例所示：

```yml
_meta:
  type: "config"
  config_version: 2

config:
  dynamic:
    authc:
      basic_internal_auth_domain:
        description: "Authenticate using HTTP basic against the internal users database"
        http_enabled: true
        order: 1
        http_authenticator:
          type: basic
          challenge: true
        authentication_backend:
          type: internal
```

此外，您可以將 `internal` 指定為 `authentication_backend` 的類型，以將內部使用者資料庫指定為驗證後端。如需此後端的相關資訊，請參閱[內部使用者資料庫](#the-internal-user-database)。

一旦將 HTTP 驗證器的類型指定為 `basic`，並將驗證後端的類型指定為 `internal`，除非您計畫搭配 HTTP 基本驗證使用其他驗證後端，否則不需要在 `config.yml` 中進行進一步組態。請繼續閱讀此類設定方式的相關考量，以及 `challenge` 設定的詳細資訊。


## challenge 設定

在大多數情況下，基本驗證適合將 `challenge` 設為 `true`。此設定定義當 HTTP 標頭中的 `Authorization` 欄位未指定時，Security 外掛程式的行為。此設定的預設值為 `true`。 

當 `challenge` 設為 `true` 時，Security 外掛程式會將狀態為 `UNAUTHORIZED` (401) 的回應傳回用戶端。如果用戶端透過瀏覽器存取叢集，這會觸發驗證對話方塊，並提示使用者輸入使用者名稱和密碼。當 HTTP 基本驗證是唯一使用的後端時，這是常見的組態。

當 `challenge` 設為 `false`，且請求中未指定 `Authorization` 標頭時，Security 外掛程式不會將 `WWW-Authenticate` 回應傳回用戶端，驗證因而失敗。當您設定的驗證網域中包含多個會發出挑戰的 `http_authenticator` 設定時，通常會使用此組態。例如，當您計畫同時使用基本驗證與 SAML 時，就可能是這種情況。如需此組態的範例與更完整的說明，請參閱 SAML 文件中的[執行多個驗證網域]({{site.url}}{{site.baseurl}}/security/authentication-backends/saml/#running-multiple-authentication-domains)。

對於給定的請求，只有一個驗證網域可以發出挑戰，因為用戶端無法同時回應兩種不同的驗證方法，例如 Kerberos 與 HTTP Basic。

對於沒有認證資訊的請求，Security 外掛程式會依遞增的 `order` 評估驗證網域，並在第一個 HTTP 驗證器設定為 `challenge: true` 的網域停止。該網域會發出挑戰，例如 401 回應或重新導向至身分提供者 (IdP)。Security 外掛程式不會使用後續的任何網域對同一個請求發出挑戰。

如果多個網域將 `challenge` 設為 ` true`，Security 外掛程式既不會拒絕該組態，也不會記錄警告。因為 `challenge` 的預設值為 `true`，請在每個不應發出挑戰的 HTTP 驗證器上明確設定 `challenge: false`。

當您定義多個 HTTP 驗證器時，請務必先排列不會發出挑戰的驗證器（例如 `proxy` 和 `clientcert`），並將會發出挑戰的 HTTP 驗證器排在最後。例如，在不會發出挑戰的 HTTP 基本驗證後端與會發出挑戰的 SAML 後端搭配的組態中，您可以在 HTTP basic 的 `authc` 網域中指定 `order: 0`，並在 SAML 網域中指定 `order: 1`。
{: .note }


## 內部使用者資料庫

使用 HTTP 基本驗證時，內部使用者資料庫會儲存內部使用者，並包含其雜湊密碼及其他使用者屬性，例如角色。使用者及其設定保存在 `internal_users.yml` 組態檔案中。如需此檔案的詳細資訊，請參閱安全性組態文件中的 [internal_users.yml]({{site.url}}{{site.baseurl}}/security/configuration/yaml/#internal_usersyml)。

