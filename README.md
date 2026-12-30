# 天主教瞻礼单（中文订阅日历）

普世教会礼仪年历的中文订阅日历，可直接订阅到 iPhone / Mac / Google 日历。
包含节庆、庆日、纪念日、主日（将临期、四旬期、复活期、常年期）与圣周等特殊日子，
移动瞻礼由复活节（computus）自动推导，中文名按中国天主教通用译名。

## 订阅链接

```
https://raw.githubusercontent.com/dididutuan/catholic-calendar/main/catholic.ics
```

- **iPhone / iPad**：日历 App → 底部「日历」→「添加日历」→「添加订阅日历」，粘贴上面的链接。
- **Mac**：日历 App → 文件 → 新建日历订阅，粘贴链接。
- **Google 日历**：设置 → 添加日历 → 通过网址添加，粘贴链接。

日历覆盖当年起 7 年，GitHub Actions 每月自动重新生成，订阅后会自动更新，无需重新添加。

## 说明

- 按普世教会通用瞻礼单（General Roman Calendar）编制，含中华殉道圣人（7月9日）。
- 主显节按 1 月 6 日、耶稣升天与基督圣体圣血节按星期四计；部分教区移至主日庆祝。
- 各地教区瞻礼或有移庆、增删，请以本堂/教区瞻礼单为准。

## 自己生成

零依赖，仅需 Python 3 标准库：

```bash
python3 generate.py            # 今年起 7 年，输出 catholic.ics
python3 generate.py 2027 5 out.ics
```
