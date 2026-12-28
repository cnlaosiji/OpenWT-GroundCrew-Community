# 作者的发布计划

每个作者仓库维护一个 `plan.json`，每个 Mod 占一项。玩家只需输入一次仓库主页。仓库本身应公开，作者可以在本地离线测试不公开的作品。

## 一项计划的写法

```json
{
  "repository": "your-account/your-mods",
  "mods": [
    {
      "zip": "packages/hello.zip",
      "author": "示例作者",
      "authorUrl": "https://example.com/profile",
      "buildId": "2.63.0.32-9501ac2dfa2269b3",
      "tags": ["陆战", "界面"],
      "mirrors": [
        {"provider":"示例网盘","url":"https://example.com/share"}
      ]
    }
  ]
}
```

这里的 example.com 是占位域名。正式发布前换成自己的链接，或删除 `authorUrl` 并将 `mirrors` 改为 `[]`。不要把本地路径、登录凭据、私密提取码写入公开文件。

## 哪些字段由你填写

- `repository` 填 GitHub 的 `owner/repo` 或仓库首页。不要填发行页、分支或压缩包地址。
- `zip` 是相对计划文件的路径。每个 Mod 一个原生 ZIP，根部直接放 `mod.json`。工具提取 `id`、`version`、`apiVersion` 和默认名称、简介。
- `author` 是显示署名。可选 `name` 和 `description` 只覆盖展示文字。作者和名称各不超过 96 个 UTF-16 单元，简介最多 2000。
- `buildId` 取自目标测试副本的 `manifests/client.json`。游戏版本名不等同于构建 ID。不要声称兼容未经验证的构建。
- `tags` 允许 0–12 个不重复标签，每个最多 24 个 UTF-16 单元。标签用于搜索，不能让普通 Mod 取得版本补丁权限。
- `authorUrl` 是可选的 B 站主页或其他公开 HTTPS 链接。玩家访问前会看到提醒、域名和完整地址。`mirrors` 为最多 6 个网盘下载入口，网盘名最长 40，网址最长 2048。公开 HTTPS 域名使用默认端口，不接受凭据、IP 或本机地址。
- `adapter` 仅供 `wop.fc` 火控使用。它与主包是同一个 Mod，玩家只点一次“下载 Mod”。其他作者不要借用该 ID 或在普通包中添加适配器。

[计划字段约束](../creator-kit/schemas/plan.schema.json) 可供编辑器和 AI 检查。字段通过后仍要执行发布工具，它还会读取 ZIP 内容。
