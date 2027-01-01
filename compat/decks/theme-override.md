---
theme:
  name: light
  override:
    default:
      margin:
        percent: 4
      colors:
        foreground: "102030"
        background: "f0e0d0"
    slide_title:
      alignment: left
      separator: true
      prefix: ">>"
      padding_top: 2
    headings:
      h1:
        prefix: "#"
        colors:
          foreground: red
    footer:
      style: template
      left: "left {author}"
      center: "**{title}**"
      right: "{current_slide} / {total_slides}"
    palette:
      colors:
        brand: "ff0000"
      classes:
        loud:
          foreground: palette:brand
          background: "000000"
title: Overrides
author: Me
---

Theme
===

# Heading

<span style="color: palette:brand">brand</span> and <span class="loud">loud</span> and <span style="background-color: blue; color: white">inline</span>

<!-- end_slide -->

Second
===

More
