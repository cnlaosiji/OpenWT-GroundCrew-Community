# OpenWT 地勤站 · 社区精选

在地勤站 0.6.5 的「更新中心」打开「社区精选」，就能浏览推荐的 Mod。无需先添加作者仓库。地勤站由社区独立维护，与游戏官方无隶属关系。

**[查看精选名单](featured.json)**　·　**[推荐一款 Mod](https://github.com/cnlaosiji/OpenWT-GroundCrew-Community/issues/new?template=featured.yml)**　·　[地勤站项目](https://github.com/cnlaosiji/OpenWT-GroundCrew)

## 模组创建贴士

**[打开 Vibe Coding 开发手册](docs/README.md)**　·　[给 AI 的任务书](creator-kit/AI-TASK.md)　·　[开发套件](creator-kit/README.md)　·　[机器可读规范](creator-kit/schemas/README.md)

第一次创作可以先在本地生成包含两个无脚本示例的发布目录。已有作品的作者可直接查阅[发布计划](docs/plan.md)和[GitHub 更新规范](docs/release.md)。手册与套件版本为 1.0.0，已随地勤站 0.6.5 本机试用版内置。工具代码按 [GPL-3.0-only](creator-kit/LICENSE) 提供。

## 首期精选

[松山猫 · 陆战 AI 火控调优](https://github.com/cnlaosiji/OpenWT-MyMods)（`wop.fc`）调整 AI 的观察、遮挡判断和行进间射击，适合希望陆战对手更接近真人操作的玩家。

## 收录方式

作者在自己的公开仓库按[地勤站作者规范](docs/release.md)发布 Mod。推荐者填写作者仓库首页、Mod ID 和推荐理由。维护者核对后才会加入精选。一个仓库可收录多款作品，每款单独选择。作者希望更正或撤下作品时，请在 [Issues](https://github.com/cnlaosiji/OpenWT-GroundCrew-Community/issues) 提供对应仓库和 ID。

启动器根据名单读取作者最新正式发行版中的相应条目。名称、版本、标签、兼容构建、下载文件和可选外链均来自作者。作者更新同一 ID 后，无需重新提交。精选只表示推荐，不代表地勤站审核或签署了每一次更新。请核对版本和来源，下载不会自动安装。

## 维护名单

编辑 main 分支根目录的 [featured.json](featured.json)。在 items 数组中增删条目或调整先后顺序，每次变更递增 revision。每个条目只有三个字段。

| 字段 | 含义 |
| --- | --- |
| repository | 公开 GitHub 仓库的 owner/repo |
| id | Mod 的稳定技术 ID |
| reason | 面向玩家的一句话推荐理由，最多 160 个 UTF-16 单元 |

同一仓库和 ID 组合只能出现一次。当前支持至多 128 个条目、32 个不同仓库。名单不存放安装包、游戏文件、脚本或下载指令。
