# Where the writing came from

## The word outlines

The outline of each word of both mushafs comes from the word cut of [quran-ws/quran-svg-elements](https://github.com/quran-ws/quran-svg-elements), which cuts the pages of [quran-ws/quran-svg](https://github.com/quran-ws/quran-svg) into words. The line positions in `index/<id>-layout.json` are read from the same files.

The Normal weight was compared, word by word for all 604 pages of both, with the word bundles of quran-svg-elements 5.0.0 (`quran-svg-elements-<id>-words.tar.gz`): each word draws the same ink. The line over the words of a prostration is part of our glyph and stands apart from the word in the bundle; it is on the same page there. The pages of the bundles draw the same ink as the pages of quran-svg 3.0.0 (`<id>-svg.zip`).

## hafs-kfgqpc-1441

`1441-AI-hafs.zip` (1441H, Hafs), the Illustrator master files published by the King Fahd Glorious Quran Printing Complex: 604 `.ai` files, one for each page. 466,430,736 bytes, SHA-256 `280c5d71ca16aaeeb3a343be1b92c76fa6df71d0671e202c026fde12402d9eef`. They are the source of the 1441 pages of quran-svg, where the download is described.

The Normal weight is the outline of the drawing of each word. Thin, ExtraLight, Light and Bold are drawn from it by Quran.ws. In Bold, an inner space of a letter that would fill in at reading size keeps the shape it has in Normal, a little smaller: 12,258 such spaces in 1405, none in 1441.

## hafs-kfgqpc-1405

The writing of the Madinah Mushaf approved in 1405H, traced by Quran.ws from a paper copy that the Complex printed in 1414H. In the tracing, 996 signs that ink had filled are drawn again, each after a sound sign of the same print. Thin, ExtraLight, Light and Bold are drawn from the Normal weight by Quran.ws. The ayah mark is the one of this edition as drawn again by Quran.ws.

## The words

The word of each code, its number and its text come from [quran-ws/quran-text](https://github.com/quran-ws/quran-text) 1.0.0 (`data/word-index.csv`). Each index file records the commit, `75bbdd2bf28743194502b7fe2c778e048f3d6e15`, one commit after the 1.0.0 tag that changes no data.

quran-text has 77,433 words in Hafs and `index/` has one code for each. The pages have 77,432 word boxes: at 72:16:1 quran-text has two words, وَأَن and لَّوِ, which the print writes as one (وَأَلَّوِ). The word bundles give it one box, and the fonts draw it as two codes, one for each part.
