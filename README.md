# python-youtube-transcript

打印 YouTube 视频的全部字幕。

## 运行

`main.py` 默认使用 Clash Verge 的本地代理端口：

```text
http://127.0.0.1:7897
```

```powershell
python main.py dQw4w9WgXcQ
```

也可以传完整 URL：

```powershell
python main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

指定字幕语言：

```powershell
python main.py dQw4w9WgXcQ --language en
```

临时更换代理端口，例如改成 `7890`：

```powershell
python main.py dQw4w9WgXcQ --proxy-port 7890
```

直接指定完整代理地址：

```powershell
python main.py dQw4w9WgXcQ --proxy http://127.0.0.1:7897
```

不使用代理，直接连接 YouTube：

```powershell
python main.py dQw4w9WgXcQ --no-proxy
```

## 如果出现 SSL / 连接 YouTube 失败

如果报错类似：

```text
SSL: UNEXPECTED_EOF_WHILE_READING
```

通常说明当前网络环境不能直接访问 YouTube，或本地代理/VPN 没有配置正确。

如果你在 Windows 上使用本地代理，例如 Clash、V2RayN、sing-box 等，端口常见是 `7890`、`7897`、`10809`。

当前代码已经默认使用 `7897`。如果你的端口不是 `7897`，可以这样换：

```powershell
python main.py dQw4w9WgXcQ --proxy-port 7890
```

