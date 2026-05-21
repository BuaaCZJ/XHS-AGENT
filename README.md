# 小红书书籍口播文案 Agent

一个极简本地 Web 应用，包含两个串联 agent：

1. 书籍核心内容 Agent：根据书名整理书籍主题、核心观点、适合传播的洞察。
2. 爆款口播文案 Agent：读取第一个 agent 的输出，结合本地固定提示词，生成小红书口播文案。

## 启动

```powershell
python run_web.py
```

然后打开：

```text
http://127.0.0.1:7860
```

DeepSeek API Key 已配置在本地 `.env` 文件中，`.env` 已加入 `.gitignore`，避免提交到仓库。
