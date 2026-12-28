# Camille（上游原版说明）

> 本文件归档自上游 [zhengjim/camille](https://github.com/zhengjim/camille) 的 README，供了解原版命令行功能与隐私合规参考资料使用。

Android App隐私合规检测辅助工具

## 简介

camille 可以 hook 住 Android 敏感接口，检测是否第三方 SDK 调用。根据隐私合规的场景，辅助检查是否符合隐私合规标准。

[隐私资料政策 wiki](https://github.com/zhengjim/camille/wiki/APP-%E4%BE%B5%E5%AE%B3%E7%94%A8%E6%88%B7%E6%9D%83%E7%9B%8A%E4%B8%93%E9%A1%B9%E6%95%B4%E6%B2%BB%E8%A1%8C%E5%8A%A8%E6%81%A2%E5%A4%8D%E4%B8%8A%E6%9E%B6%E6%B5%81%E7%A8%8B)

## 原版安装与用法

环境：python3、frida、已 root 并运行 `frida-server` 的 Android 设备。

```bash
pip install -r requirements.txt
python camille.py -h
```

详细参数用法见 [使用说明文档](use.md) 与 [隐私检测场景](detection_scene.md)。

## 上游更新日志（2022-2023）

- 2023-03-14：新增敏感接口
- 2022-12-12：修复 Android 13 兼容性问题
- 2022-11-25：修复截图 bug、优化 hook 方法支持传参数过滤
- 2022-11-21：新增可指定 frida-server 用于对抗 frida 检测，参数 `-H`、修复模拟器没有 sdcard 目录报错问题
- 2022-11-15：新增多设备指定功能
- 2022-11-03：添加同意隐私合规状态（需人工确认）、第三方 SDK 识别、可 hook 构造函数（`$init`）
- 2022-10-26：支持加载外部脚本文件
- 2022-07-08：添加 attach hook，避免加固包不能 hook
- 2022-06-22：封装 hook 方法，支持用户自定义 hook 方法

## 参考链接（上游）

- https://github.com/Dawnnnnnn/APPPrivacyDetect
- https://github.com/r0ysue/r0capture/
- https://github.com/ChenJunsen/Hegui3.0
