# 创建和验证游戏 Mod

游戏读取 ZIP 根目录的 `mod.json`。地勤站读取发布目录。先让本地工程通过游戏 SDK 的检查，再做展示和分发。

## 最小 API 2 工程

文件位置为 `creator-kit/source/hello/mod.json`。它只声明身份和空内容，默认关闭，适合第一轮联调。

```json
{
  "apiVersion": 2,
  "id": "sample.hello",
  "name": "第一个示例",
  "version": "1.0.0",
  "description": "仅展示，不改变游戏内容。",
  "defaultEnabled": false,
  "provides": [],
  "patches": [],
  "dependencies": []
}
```

技术 ID 建议使用个人命名空间，例如 `pinecat.range_card`。中文名称和作者署名可以独立修改。升级沿用同一 ID，递增三段数字版本，避免把旧用户识别成安装了另一个 Mod。

## 用目标游戏提供的工具构建

以下命令在套件的 `creator-kit` 目录执行。第一行改成你自己的 OpenWT 测试副本根目录，里面必须有 ModSDK、runtime 和 manifests。首次执行请确保 `packages/hello-built.zip` 尚不存在。

```powershell
$game = 'D:\OpenWT-Test'
$py = Join-Path $game 'runtime\python\python.exe'
$sdk = Join-Path $game 'ModSDK\openwt_mod_sdk.py'
$env:OpenWT_GAME_ROOT = $game
& $py -B -X utf8 $sdk validate .\source\hello --isolated
if ($LASTEXITCODE) { throw '源码未通过检查' }
& $py -B -X utf8 $sdk pack .\source\hello .\packages\hello-built.zip --isolated
if ($LASTEXITCODE) { throw '打包失败' }
& $py -B -X utf8 $sdk validate .\packages\hello-built.zip --isolated
if ($LASTEXITCODE) { throw 'ZIP 未通过检查' }
Get-FileHash .\packages\hello-built.zip -Algorithm SHA256
```

将计划中第一项的 `zip` 改成 `packages/hello-built.zip`，再生成发布目录。不要把新包作为第三个条目追加，同一仓库不能重复收录同一 ID。

## 给 AI 的本机资料

- `ModSDK/schemas/mod-manifest.schema.json` 定义原生字段。`ModSDK/examples` 和 `ModSDK/templates` 提供目标版本用法。
- 阅读 `ModSDK/docs` 的原生模组编排和接口说明。用下面的只读查询验证能力名称和参数，再按目标资源类型设计 `provides` 或 `patches`。

```powershell
& $py -B -X utf8 $sdk capabilities list --caller sdk
& $py -B -X utf8 $sdk capabilities describe resources.search
```

`--isolated` 适用于上面的命令和已验证的 1.0.2 SDK。依赖其他 Mod 时按本机帮助为 validate 或 pack 指定 `--with`。静态通过并不能证明脚本已挂载，仍需在测试副本中验证。
