# 发布与交付

## GitHub

目标公开仓库：`amytangforknowledge-star/um-sorting-hat`。本地准备好代码不等于远端仓库已经创建。新建仓库需要已登录的GitHub网页或具备仓库创建能力的凭据。

仓库创建后，将源码推送到`main`。如需网页上线，在GitHub Pages中选择从`main`分支根目录发布；发布后应检查首页、音频、完整18题及证书下载。设置Pages和生成ZIP是不同步骤，不应把ZIP交付表述成已上线。

## 小红书

上传`dist/UM-XHS-1.0.0.zip`，不要再包一层目录。根目录包括：

```text
index.html
style.css
data.js
engine.js
app.js
assets/
```

此结构与用户提供的MUST-XHS-1.0.1一致。应用检测`window.xhs.miniTool`，存在时优先使用`writeTempFile`与`saveImageToPhotosAlbum`；没有接口时展示PNG供长按或截图。相册写入拒绝时显示失败提示，不冒报成功。

音乐需点击音乐开关，不自动播放。安全区通过`getWindowInfo`适配。未调用接口的真实平台版本限制仍需实际上传后验证。

## 内容维护

编辑器只能修改展示文字，不修改评分映射与单位正式名称。新课程获批、单位更名或迁移时，需要更新目录来源、核对日期、路径和可到达性检查。

本科课程目前按2026/2027已发布官方清单整理。2027/2028研究生目录中的待批准条目保留说明，但默认不作结果。所有来源都可在游戏“方法与来源”及学术图鉴中查看。
