---
theme:
  name: dark
  override:
    default:
      margin:
        fixed: 0
      colors:
        background: "120608"
    slide_title:
      colors:
        foreground: "ff3344"
    pty_output:
      colors:
        foreground: "120608"
        background: "120608"
    footer:
      style: empty
---

```bash +exec_replace +pty:standby:62:18
python3 mystery.py title
```

<!-- end_slide -->

```bash +exec_replace +pty:standby:62:18
python3 mystery.py victim
```

<!-- end_slide -->

```bash +exec_replace +pty:standby:62:18
python3 mystery.py weapon
```

<!-- end_slide -->

```bash +exec_replace +pty:standby:62:18
python3 mystery.py clear
```

<!-- end_slide -->

```bash +exec_replace +pty:standby:62:18
python3 mystery.py finale
```
