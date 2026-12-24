# clrs.cc, and how to tone it down

Joshua likes the clrs.cc set (2026-12-24). As they come they are for small things. On a big field most of them glare.

| Name | Hex | OKLCH L, C, h | Use as it comes |
|---|---|---|---|
| navy | #001f3f | .24 .07 252 | dark background |
| blue | #0074D9 | .56 .18 254 | small cells |
| aqua | #7FDBFF | .85 .10 225 | light text on navy, small cells |
| teal | #39CCCC | .77 .12 195 | small cells |
| olive | #3D9970 | .62 .11 161 | small cells |
| green | #2ECC40 | .74 .22 144 | a success dot |
| lime | #01FF70 | .87 .25 149 | never |
| yellow | #FFDC00 | .90 .19 97 | small cells, dark ink on it |
| orange | #FF851B | .74 .18 53 | small cells, dark ink on it |
| red | #FF4136 | .66 .23 28 | errors |
| maroon | #85144b | .41 .15 358 | light mode accent text |
| fuchsia, purple | #F012BE, #B10DC9 | .65 .27 341 / .55 .26 321 | never: no purple |

**To make a field out of one:** keep its hue, take the chroma down to .08 to .12, and move the lightness to .50 with white text (dark mode) or .83 with ink text (light mode). Teal becomes #007779 and #84d9d8.
**To make a cell softer:** keep the hue and lightness, take 10 to 20 percent off the chroma. Blue #56a3e8, teal #35bfb8, yellow #f8d03c, orange #f99a4b.
**Ink and neutrals:** tint them with the field's hue. Dark #001f38, card #052b47, line #1c4a67, muted #a7c4d6. Light #f6fbfd, card #ffffff, line #c8e2ea, muted #3f5d70, ink #00233d.
