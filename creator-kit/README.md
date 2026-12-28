# 地勤站 Mod 开发套件 1.0.0

解压后从本目录运行命令。先备好 Python 3.9 或更新版本。源码、两个无脚本示例和发布工具都在本地，不需要个人令牌。

    python -B publish.py --plan plan.json --out release-001
    python -B -m unittest -v test_publish.py

首次测试会生成两个示例 ZIP 和两份兼容的目录清单。输出目录不能已存在。示例计划内的仓库、作者、主页和网盘内容请换成自己的；没有可选外链时删除相应字段。不要把示例作者当作你自己的署名。

- [完整手册](../docs/README.md) · [AI 任务书](AI-TASK.md) · [示例工程](source/hello/mod.json)
- [发布计划](plan.json) · [三份机器可读规范](schemas/README.md) · [工具许可证](LICENSE)

套件不包含 OpenWT 本体或 ModSDK。使用游戏功能接口时，先查对应版本随附的 SDK。此发布工具不上传、不改游戏、不安装 Mod。
