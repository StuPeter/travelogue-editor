# 本地样张板

在制作目录写 plan.json，路径相对该文件，使用本期照片或渲染页。示例文件名需替换。

```json
{"name":"沿途","title":"桥那边","covers":["bridge.jpg","friends.jpg","sand.jpg"],
 "spreads":[{"left":"bridge.jpg","right":"friends.jpg","beat":"先看桥，再看手里的鞋","intensity":4,"density":1},
 {"left":"sand.jpg","right":"shoes.jpg","beat":"停在鞋底的沙","intensity":2,"density":1}]}
```

在 Skill 根目录运行 `python scripts/proof_board.py /path/to/plan.json`，打开旁边的 plan.proof.html。仅在本地使用，含照片绝对路径，不随刊分发。支持 PNG、JPEG、WebP。封面依次试满版、留边原幅、横向暗场，按实际意图选 1–3 张。跨页左右可先放候选图，定稿复核时换成实际渲染的左右页。橙绿条显示编辑手填的 1–5 级判断，连续三组完全相同时提醒检查。工具不分析照片，默认居中裁切只供构图探索，必须再做正式样张并复核主体和文字。
