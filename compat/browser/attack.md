---
title: '\</script>\<script>parent.attacked = attacked = true\</script>'
---

`<img src=x onerror="parent.attacked = attacked = true">`

`</script><script>parent.attacked = attacked = true</script>`

[bad](javascript:parent.attacked=true) [fine](https://example.com/?a="><script>)

```html
<!--</noscript><script>attacked = true</script>-->
```
