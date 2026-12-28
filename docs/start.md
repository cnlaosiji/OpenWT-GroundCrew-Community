# 从示例到第一份发布目录

第一次使用，先跑通随附的两个无脚本示例。你将得到一份包含两个独立 Mod 的发布目录。整个练习不需要账号，也不会安装 Mod。

## 准备工作

1. 在“模组创建贴士”中选择“导出开发套件”，把 ZIP 解压到独立的可写目录。不要在游戏安装目录里做实验。
2. 打开解压后的 `creator-kit` 文件夹。在地址栏输入 `pwsh` 回车，或在这里打开终端。准备 Python 3.9 或更新版本，示例工具只用标准库。
3. 请 AI 先阅读套件中的 `AI-TASK.md`、`plan.json` 和 `schemas`。本机 ModSDK 另随 OpenWT 提供，仅在开发游戏功能时需要。

## 生成第一份目录

```powershell
python --version
python -B publish.py --plan plan.json --out release-001
```

随附计划里的一个示例带有作者主页。输出应包含 `groundcrew-mods.json`、`groundcrew-mods-v2.json`、`sample.hello.zip` 和 `sample.another.zip`，共两个 Mod。两份目录共用同样的 ZIP。重复测试换用新的输出目录，工具不会覆盖旧目录。

## 换成自己的作品

- 在 `source/hello` 中查看最小工程。示例只验证流程，不会改变游戏表现。
- 将自己的 API 2 ZIP 放进 `packages`。修改 `plan.json`，替换仓库、作者、构建和示例链接。删除不需要的示例条目。
- 在“作者的发布计划”中核对字段。只把本次输出目录里的文件作为发行附件，别把整个开发目录上传。

**本机操作与公开发布分开。** 看到“已生成”只说明本地打包完成。发布前还要检查许可、隐私和实际游戏表现。
