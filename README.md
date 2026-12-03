# Obsidian Knowledge Base Importer

一个 WorkBuddy skill：把散落在磁盘各处的课程/书籍资料（课件 pptx/pdf、开源书源文件、教材 PDF、代码等）导入 Obsidian，并整理成结构化、可顺畅导航的知识库。

## 能做什么

- 按「课程 → 章节 → 小节/资源」三级结构组织资料
- 自动生成带双向链接的导航体系（总主页 → 课程主页 → 章节导航页）
- 支持中英双语小节链接（如 `[[ndarray|ndarray · 数据操作]]`）
- 安全地清理原始文件（先列清单、确认后再删）

## 使用场景

对 WorkBuddy 说类似的话即可触发：

- 「把 XX 资料导入 Obsidian 整理成知识库」
- 「按课程分类整理这些资料」
- 「导入资料到 Obsidian」

## 安装

将 `SKILL.md` 放入用户级 skill 目录：

```
~/.workbuddy/skills/obsidian-knowledge-base-importer/SKILL.md
```

## 核心要点

这个 skill 沉淀了一次完整导入任务的关键经验，尤其是 Obsidian 双向链接的坑：

- `[[链接]]` 只按**文件名**解析，不认路径、不认文件夹名
- 指向文件夹的链接会生成 0 字节空笔记，并抢占同名链接
- 多门课的「课程主页」必须用唯一命名，避免同名冲突

详见 `SKILL.md` 中的「导航规范」一节。

## License

MIT
